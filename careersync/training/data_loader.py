"""
Data Loader for ConvoFM Training
Handles data preprocessing and dataset creation for resume-job matching
"""

import pandas as pd
import numpy as np
import torch
from torch.utils.data import Dataset, DataLoader
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split
from typing import Dict, List, Tuple, Optional, Any
import logging
import os

logger = logging.getLogger(__name__)

class DataPreprocessor:
    """Preprocessor for ConvoFM training data"""
    
    def __init__(self):
        self.label_encoders = {}
        self.scaler = StandardScaler()
        self.field_dims = []
        self.feature_columns = []
        self.target_column = None
        self.is_fitted = False
    
    def fit(self, df: pd.DataFrame, feature_columns: List[str], target_column: str):
        """
        Fit the preprocessor on training data
        
        Args:
            df: Input dataframe
            feature_columns: List of feature column names
            target_columns: Target column name
        """
        self.feature_columns = feature_columns
        self.target_column = target_column
        
        # Fit label encoders for categorical features
        for col in feature_columns:
            if df[col].dtype == 'object' or df[col].dtype.name == 'category':
                le = LabelEncoder()
                # Handle missing values
                df_col = df[col].fillna('unknown')
                le.fit(df_col.astype(str))
                self.label_encoders[col] = le
                self.field_dims.append(len(le.classes_))
            else:
                # For numerical features, we'll bin them
                unique_vals = df[col].nunique()
                if unique_vals > 100:  # If too many unique values, bin them
                    self.field_dims.append(100)  # Use 100 bins
                else:
                    self.field_dims.append(unique_vals)
        
        self.is_fitted = True
        logger.info(f"Preprocessor fitted with field dimensions: {self.field_dims}")
    
    def transform(self, df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """
        Transform data using fitted preprocessor
        
        Args:
            df: Input dataframe
            
        Returns:
            Tuple of (features, targets)
        """
        if not self.is_fitted:
            raise ValueError("Preprocessor must be fitted before transform")
        
        features = []
        
        for i, col in enumerate(self.feature_columns):
            if col in self.label_encoders:
                # Categorical feature
                df_col = df[col].fillna('unknown').astype(str)
                # Handle unseen categories
                le = self.label_encoders[col]
                encoded = []
                for val in df_col:
                    try:
                        encoded.append(le.transform([val])[0])
                    except ValueError:
                        # Unseen category, assign to 0 (or create 'unknown' class)
                        encoded.append(0)
                features.append(np.array(encoded))
            else:
                # Numerical feature - bin it
                col_data = df[col].fillna(df[col].median())
                if self.field_dims[i] == 100:  # Binned feature
                    binned = pd.cut(col_data, bins=100, labels=False, duplicates='drop')
                    binned = binned.fillna(0).astype(int)
                    features.append(binned.values)
                else:
                    # Small number of unique values, use as is
                    features.append(col_data.values.astype(int))
        
        # Stack features
        X = np.column_stack(features)
        
        # Get targets
        y = df[self.target_column].values
        
        return X, y
    
    def fit_transform(self, df: pd.DataFrame, feature_columns: List[str], target_column: str) -> Tuple[np.ndarray, np.ndarray]:
        """Fit and transform in one step"""
        self.fit(df, feature_columns, target_column)
        return self.transform(df)

class RecommendationDataset(Dataset):
    """PyTorch Dataset for recommendation data"""
    
    def __init__(self, features: np.ndarray, targets: np.ndarray):
        self.features = torch.LongTensor(features)
        self.targets = torch.FloatTensor(targets)
    
    def __len__(self):
        return len(self.features)
    
    def __getitem__(self, idx):
        return self.features[idx], self.targets[idx]

def load_csv_data(file_path: str, feature_columns: Optional[List[str]] = None, 
                  target_column: Optional[str] = None) -> Tuple[pd.DataFrame, List[str], str]:
    """
    Load CSV data and auto-detect columns if not specified
    
    Args:
        file_path: Path to CSV file
        feature_columns: List of feature columns (auto-detected if None)
        target_column: Target column name (auto-detected if None)
    
    Returns:
        Tuple of (dataframe, feature_columns, target_column)
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    
    df = pd.read_csv(file_path)
    logger.info(f"Loaded data with shape: {df.shape}")
    
    # Auto-detect target column if not specified
    if target_column is None:
        target_candidates = ['label', 'target', 'rating', 'score', 'y', 'match_score']
        for candidate in target_candidates:
            if candidate in df.columns:
                target_column = candidate
                break
        
        if target_column is None:
            # Use last column as target
            target_column = df.columns[-1]
            logger.warning(f"Could not auto-detect target. Using last column: {target_column}")
    
    # Auto-detect feature columns if not specified
    if feature_columns is None:
        # Exclude ID columns and target column
        id_columns = ['id', 'user_id', 'job_id', 'index']
        feature_columns = [col for col in df.columns 
                          if col != target_column and col not in id_columns]
        logger.info(f"Auto-detected feature columns: {feature_columns}")
    
    return df, feature_columns, target_column

def create_sample_data(n_samples: int = 10000, n_fields: int = 4, 
                      save_path: Optional[str] = None) -> pd.DataFrame:
    """
    Create sample recommendation data for testing
    
    Args:
        n_samples: Number of samples to generate
        n_fields: Number of feature fields
        save_path: Path to save the data (optional)
    
    Returns:
        Generated dataframe
    """
    np.random.seed(42)
    
    data = {}
    
    # Generate categorical features
    for i in range(n_fields):
        if i == 0:  # User ID
            data[f'field_{i+1}'] = np.random.randint(1, 1000, n_samples)
        elif i == 1:  # Item ID
            data[f'field_{i+1}'] = np.random.randint(1, 500, n_samples)
        else:  # Other categorical features
            data[f'field_{i+1}'] = np.random.randint(0, 50, n_samples)
    
    # Generate target (rating/score)
    # Create some correlation with features for realistic data
    base_score = (data['field_1'] % 10) / 10.0  # User preference
    item_quality = (data['field_2'] % 20) / 20.0  # Item quality
    noise = np.random.normal(0, 0.1, n_samples)
    
    data['rating'] = np.clip(base_score + item_quality + noise, 0, 1)
    
    df = pd.DataFrame(data)
    
    if save_path:
        df.to_csv(save_path, index=False)
        logger.info(f"Sample data saved to: {save_path}")
    
    return df

def create_data_loaders(df: pd.DataFrame, feature_columns: List[str], target_column: str,
                       test_size: float = 0.2, batch_size: int = 256, 
                       random_state: int = 42) -> Tuple[DataLoader, DataLoader, DataPreprocessor]:
    """
    Create train and validation data loaders
    
    Args:
        df: Input dataframe
        feature_columns: List of feature column names
        target_column: Target column name
        test_size: Fraction of data to use for validation
        batch_size: Batch size for data loaders
        random_state: Random seed
    
    Returns:
        Tuple of (train_loader, val_loader, preprocessor)
    """
    # Split data
    train_df, val_df = train_test_split(df, test_size=test_size, random_state=random_state)
    
    # Initialize and fit preprocessor
    preprocessor = DataPreprocessor()
    X_train, y_train = preprocessor.fit_transform(train_df, feature_columns, target_column)
    X_val, y_val = preprocessor.transform(val_df)
    
    # Create datasets
    train_dataset = RecommendationDataset(X_train, y_train)
    val_dataset = RecommendationDataset(X_val, y_val)
    
    # Create data loaders
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False)
    
    logger.info(f"Created data loaders - Train: {len(train_dataset)}, Val: {len(val_dataset)}")
    
    return train_loader, val_loader, preprocessor

# Resume-Job specific data processing
def create_resume_job_sample_data(n_samples: int = 5000, save_path: Optional[str] = None) -> pd.DataFrame:
    """Create sample resume-job matching data"""
    np.random.seed(42)
    
    # Sample skills and domains
    skills = ['python', 'java', 'javascript', 'react', 'django', 'mysql', 'aws', 'docker']
    domains = ['backend', 'frontend', 'fullstack', 'data_science', 'devops']
    experience_levels = ['entry', 'mid', 'senior', 'expert']
    
    data = {
        'user_id': range(1, n_samples + 1),
        'job_id': np.random.randint(1, 1000, n_samples),
        'user_skills': [','.join(np.random.choice(skills, size=np.random.randint(2, 6), replace=False)) 
                       for _ in range(n_samples)],
        'job_skills': [','.join(np.random.choice(skills, size=np.random.randint(3, 7), replace=False)) 
                      for _ in range(n_samples)],
        'user_domain': np.random.choice(domains, n_samples),
        'job_domain': np.random.choice(domains, n_samples),
        'user_experience': np.random.choice(experience_levels, n_samples),
        'job_experience': np.random.choice(experience_levels, n_samples),
    }
    
    # Generate realistic match scores
    match_scores = []
    for i in range(n_samples):
        user_skills_set = set(data['user_skills'][i].split(','))
        job_skills_set = set(data['job_skills'][i].split(','))
        
        # Skill overlap
        skill_overlap = len(user_skills_set & job_skills_set) / len(job_skills_set)
        
        # Domain match
        domain_match = 1.0 if data['user_domain'][i] == data['job_domain'][i] else 0.3
        
        # Experience match
        exp_levels = {'entry': 0, 'mid': 1, 'senior': 2, 'expert': 3}
        user_exp = exp_levels[data['user_experience'][i]]
        job_exp = exp_levels[data['job_experience'][i]]
        exp_match = 1.0 if user_exp >= job_exp else max(0.3, user_exp / job_exp)
        
        # Combined score with noise
        score = (skill_overlap * 0.5 + domain_match * 0.3 + exp_match * 0.2)
        score += np.random.normal(0, 0.1)  # Add noise
        score = np.clip(score, 0, 1)
        
        match_scores.append(score)
    
    data['match_score'] = match_scores
    
    df = pd.DataFrame(data)
    
    if save_path:
        df.to_csv(save_path, index=False)
        logger.info(f"Resume-job sample data saved to: {save_path}")
    
    return df

# Example usage
if __name__ == "__main__":
    # Test data loading
    print("Testing data loader...")
    
    # Create sample data
    sample_df = create_sample_data(n_samples=1000, n_fields=4)
    print(f"Sample data shape: {sample_df.shape}")
    print(f"Sample data columns: {list(sample_df.columns)}")
    
    # Test data loading
    feature_cols = ['field_1', 'field_2', 'field_3', 'field_4']
    target_col = 'rating'
    
    train_loader, val_loader, preprocessor = create_data_loaders(
        sample_df, feature_cols, target_col, batch_size=32
    )
    
    print(f"Field dimensions: {preprocessor.field_dims}")
    print(f"Train batches: {len(train_loader)}")
    print(f"Val batches: {len(val_loader)}")
    
    # Test a batch
    features, targets = next(iter(train_loader))
    print(f"Batch features shape: {features.shape}")
    print(f"Batch targets shape: {targets.shape}")
    
    print("✓ Data loader test passed!")
