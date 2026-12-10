"""
ConvoFM Model for Jupyter Notebook Training
Compatible with the notebook's expected interface
"""

import torch
import torch.nn as nn
import numpy as np
from dataclasses import dataclass
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)

@dataclass
class ConvFMConfig:
    """Configuration for ConvoFM model"""
    embed_dim: int = 64
    num_filters: int = 100
    filter_sizes: List[int] = None
    dropout: float = 0.2
    use_bn: bool = True
    
    def __post_init__(self):
        if self.filter_sizes is None:
            self.filter_sizes = [3, 4, 5]

class ConvFM(nn.Module):
    """
    ConvoFM Model for Resume-Job Matching
    Simplified PyTorch implementation for training
    """
    
    def __init__(self, field_dims: List[int], config: ConvFMConfig):
        super(ConvFM, self).__init__()
        self.field_dims = field_dims
        self.config = config
        self.num_fields = len(field_dims)
        
        # Embedding layers for each field
        self.embeddings = nn.ModuleList([
            nn.Embedding(dim, config.embed_dim) 
            for dim in field_dims
        ])
        
        # Convolutional layers
        self.conv_layers = nn.ModuleList([
            nn.Conv1d(config.embed_dim, config.num_filters, kernel_size=size)
            for size in config.filter_sizes
        ])
        
        # Batch normalization
        if config.use_bn:
            self.batch_norms = nn.ModuleList([
                nn.BatchNorm1d(config.num_filters)
                for _ in config.filter_sizes
            ])
        
        # Dropout
        self.dropout = nn.Dropout(config.dropout)
        
        # Final layers
        conv_output_dim = len(config.filter_sizes) * config.num_filters
        self.fc_layers = nn.Sequential(
            nn.Linear(conv_output_dim + self.num_fields * config.embed_dim, 256),
            nn.ReLU(),
            nn.Dropout(config.dropout),
            nn.Linear(256, 64),
            nn.ReLU(),
            nn.Dropout(config.dropout),
            nn.Linear(64, 1)
        )
        
        # Initialize weights
        self._init_weights()
    
    def _init_weights(self):
        """Initialize model weights"""
        for embedding in self.embeddings:
            nn.init.xavier_uniform_(embedding.weight)
        
        for conv in self.conv_layers:
            nn.init.xavier_uniform_(conv.weight)
            nn.init.zeros_(conv.bias)
        
        for layer in self.fc_layers:
            if isinstance(layer, nn.Linear):
                nn.init.xavier_uniform_(layer.weight)
                nn.init.zeros_(layer.bias)
    
    def forward(self, x):
        """
        Forward pass
        
        Args:
            x: Input tensor of shape (batch_size, num_fields)
        
        Returns:
            Output tensor of shape (batch_size, 1)
        """
        batch_size = x.size(0)
        
        # Get embeddings for each field
        embedded_fields = []
        for i, embedding in enumerate(self.embeddings):
            embedded = embedding(x[:, i])  # (batch_size, embed_dim)
            embedded_fields.append(embedded)
        
        # Stack embeddings: (batch_size, num_fields, embed_dim)
        embedded = torch.stack(embedded_fields, dim=1)
        
        # Prepare for convolution: (batch_size, embed_dim, num_fields)
        conv_input = embedded.transpose(1, 2)
        
        # Apply convolutional layers
        conv_outputs = []
        for i, conv in enumerate(self.conv_layers):
            conv_out = conv(conv_input)  # (batch_size, num_filters, conv_length)
            
            # Apply batch normalization if enabled
            if self.config.use_bn:
                conv_out = self.batch_norms[i](conv_out)
            
            # Apply ReLU and max pooling
            conv_out = torch.relu(conv_out)
            conv_out = torch.max_pool1d(conv_out, kernel_size=conv_out.size(2))
            conv_out = conv_out.squeeze(2)  # (batch_size, num_filters)
            
            conv_outputs.append(conv_out)
        
        # Concatenate conv outputs
        conv_features = torch.cat(conv_outputs, dim=1)  # (batch_size, total_filters)
        
        # Flatten original embeddings
        flat_embeddings = embedded.view(batch_size, -1)  # (batch_size, num_fields * embed_dim)
        
        # Combine conv features with original embeddings
        combined_features = torch.cat([conv_features, flat_embeddings], dim=1)
        
        # Apply dropout
        combined_features = self.dropout(combined_features)
        
        # Final prediction
        output = self.fc_layers(combined_features)
        
        return output

# Compatibility classes for the notebook
class ImprovedConvFMConfig(ConvFMConfig):
    """Improved configuration with additional parameters"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.use_attention = kwargs.get('use_attention', True)
        self.attention_dim = kwargs.get('attention_dim', 32)

class ImprovedConvFM(ConvFM):
    """Improved ConvoFM with attention mechanism"""
    def __init__(self, field_dims: List[int], config: ImprovedConvFMConfig):
        super().__init__(field_dims, config)
        
        # Add attention mechanism
        if hasattr(config, 'use_attention') and config.use_attention:
            self.attention = nn.MultiheadAttention(
                embed_dim=config.embed_dim,
                num_heads=4,
                dropout=config.dropout
            )

class FocalLoss(nn.Module):
    """Focal Loss for handling imbalanced datasets"""
    def __init__(self, alpha=1, gamma=2, reduction='mean'):
        super(FocalLoss, self).__init__()
        self.alpha = alpha
        self.gamma = gamma
        self.reduction = reduction
    
    def forward(self, inputs, targets):
        ce_loss = nn.functional.cross_entropy(inputs, targets, reduction='none')
        pt = torch.exp(-ce_loss)
        focal_loss = self.alpha * (1 - pt) ** self.gamma * ce_loss
        
        if self.reduction == 'mean':
            return focal_loss.mean()
        elif self.reduction == 'sum':
            return focal_loss.sum()
        else:
            return focal_loss

# Training utilities
def train_epoch(model, train_loader, optimizer, criterion, device, is_binary=True):
    """Train model for one epoch"""
    model.train()
    total_loss = 0
    num_batches = 0
    
    for batch_idx, (features, targets) in enumerate(train_loader):
        features = features.to(device)
        targets = targets.to(device)
        
        optimizer.zero_grad()
        outputs = model(features)
        
        if is_binary:
            outputs = outputs.squeeze()
            targets = targets.float()
        
        loss = criterion(outputs, targets)
        loss.backward()
        optimizer.step()
        
        total_loss += loss.item()
        num_batches += 1
    
    return total_loss / num_batches

def evaluate_model(model, val_loader, criterion, device, is_binary=True):
    """Evaluate model on validation set"""
    model.eval()
    total_loss = 0
    num_batches = 0
    all_predictions = []
    all_targets = []
    
    with torch.no_grad():
        for features, targets in val_loader:
            features = features.to(device)
            targets = targets.to(device)
            
            outputs = model(features)
            
            if is_binary:
                outputs = outputs.squeeze()
                targets = targets.float()
                predictions = torch.sigmoid(outputs)
            else:
                predictions = outputs.squeeze()
            
            loss = criterion(outputs, targets)
            total_loss += loss.item()
            num_batches += 1
            
            all_predictions.extend(predictions.cpu().numpy())
            all_targets.extend(targets.cpu().numpy())
    
    avg_loss = total_loss / num_batches
    return avg_loss, np.array(all_predictions), np.array(all_targets)

# Example usage and testing
if __name__ == "__main__":
    # Test the model
    print("Testing ConvoFM Model...")
    
    # Create sample configuration
    config = ConvFMConfig(
        embed_dim=32,
        num_filters=50,
        filter_sizes=[2, 3, 4],
        dropout=0.2
    )
    
    # Create sample field dimensions (vocabulary sizes)
    field_dims = [1000, 500, 200, 100]  # Example: user_id, job_id, location, skill
    
    # Initialize model
    model = ConvFM(field_dims, config)
    
    # Create sample input
    batch_size = 16
    num_fields = len(field_dims)
    sample_input = torch.randint(0, min(field_dims), (batch_size, num_fields))
    
    # Forward pass
    output = model(sample_input)
    print(f"Input shape: {sample_input.shape}")
    print(f"Output shape: {output.shape}")
    print("✓ ConvoFM model test passed!")
