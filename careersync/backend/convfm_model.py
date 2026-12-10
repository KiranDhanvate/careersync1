"""
ConvFM Model for CareerSync
Conversational Factorization Machine for Resume-Job Matching
"""

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import StandardScaler
import re
import logging

logger = logging.getLogger(__name__)

class ConvFMModel:
    def __init__(self):
        self.tfidf_vectorizer = TfidfVectorizer(
            max_features=5000,
            stop_words='english',
            ngram_range=(1, 2),
            min_df=1,
            max_df=0.95
        )
        self.scaler = StandardScaler()
        self.is_fitted = False
        
        # Skill categories for enhanced matching
        self.skill_categories = {
            'programming': {
                'skills': ['Python', 'Java', 'JavaScript', 'C++', 'C#', 'PHP', 'Ruby', 'Go', 'Rust'],
                'weight': 1.5
            },
            'web_development': {
                'skills': ['React', 'Angular', 'Vue.js', 'Node.js', 'Django', 'Flask', 'HTML', 'CSS'],
                'weight': 1.3
            },
            'data_science': {
                'skills': ['Machine Learning', 'Deep Learning', 'TensorFlow', 'PyTorch', 'Pandas', 'NumPy'],
                'weight': 1.4
            },
            'cloud_devops': {
                'skills': ['AWS', 'Azure', 'GCP', 'Docker', 'Kubernetes', 'CI/CD', 'Jenkins'],
                'weight': 1.2
            },
            'databases': {
                'skills': ['MySQL', 'PostgreSQL', 'MongoDB', 'Redis', 'Oracle', 'Elasticsearch'],
                'weight': 1.1
            }
        }

    def preprocess_text(self, text):
        """Preprocess text for better matching"""
        if not text:
            return ""
        
        # Convert to lowercase
        text = text.lower()
        
        # Remove special characters but keep spaces
        text = re.sub(r'[^a-zA-Z0-9\s+#.]', ' ', text)
        
        # Handle programming languages and technologies
        text = re.sub(r'\bc\+\+\b', 'cplusplus', text)
        text = re.sub(r'\bc#\b', 'csharp', text)
        text = re.sub(r'\b\.net\b', 'dotnet', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text

    def extract_features(self, resume_text, job_descriptions):
        """Extract TF-IDF features from resume and job descriptions"""
        try:
            # Preprocess texts
            resume_processed = self.preprocess_text(resume_text)
            job_descriptions_processed = [self.preprocess_text(desc) for desc in job_descriptions]
            
            # Combine all texts for fitting
            all_texts = [resume_processed] + job_descriptions_processed
            
            # Fit and transform
            tfidf_matrix = self.tfidf_vectorizer.fit_transform(all_texts)
            
            # Split back into resume and job features
            resume_features = tfidf_matrix[0]
            job_features = tfidf_matrix[1:]
            
            return resume_features, job_features
            
        except Exception as e:
            logger.error(f"Error extracting features: {e}")
            raise

    def calculate_skill_match(self, resume_text, job_description):
        """Calculate skill-based matching score"""
        resume_lower = resume_text.lower()
        job_lower = job_description.lower()
        
        total_score = 0
        total_weight = 0
        skill_matches = []
        
        for category, data in self.skill_categories.items():
            category_matches = 0
            category_total = 0
            
            for skill in data['skills']:
                skill_lower = skill.lower()
                resume_has_skill = skill_lower in resume_lower
                job_requires_skill = skill_lower in job_lower
                
                if job_requires_skill:
                    category_total += 1
                    if resume_has_skill:
                        category_matches += 1
                        skill_matches.append(skill)
            
            if category_total > 0:
                category_score = (category_matches / category_total) * data['weight']
                total_score += category_score
                total_weight += data['weight']
        
        # Normalize score
        final_score = total_score / total_weight if total_weight > 0 else 0
        
        return final_score, skill_matches

    def calculate_experience_match(self, resume_experience, job_description):
        """Calculate experience-based matching score"""
        # Extract required experience from job description
        exp_patterns = [
            r'(\d+)\+?\s*(?:years?|yrs?)(?:\s+of)?\s+(?:experience|exp)',
            r'(\d+)\s*to\s*(\d+)\s*(?:years?|yrs?)',
            r'minimum\s+(\d+)\s*(?:years?|yrs?)',
        ]
        
        required_exp = 0
        for pattern in exp_patterns:
            matches = re.findall(pattern, job_description.lower())
            if matches:
                if isinstance(matches[0], tuple):
                    required_exp = int(matches[0][0])  # Take minimum from range
                else:
                    required_exp = int(matches[0])
                break
        
        if required_exp == 0:
            return 0.8  # Neutral score if no experience requirement found
        
        # Calculate match score
        if resume_experience >= required_exp:
            return 1.0
        elif resume_experience >= required_exp * 0.8:
            return 0.9
        elif resume_experience >= required_exp * 0.6:
            return 0.7
        elif resume_experience >= required_exp * 0.4:
            return 0.5
        else:
            return 0.3

    def calculate_matches(self, resume_text, jobs):
        """
        Calculate match scores between resume and jobs using ConvFM approach
        """
        try:
            if not jobs:
                return []
            
            # Extract job descriptions
            job_descriptions = [job.get('description', '') for job in jobs]
            
            # Calculate TF-IDF similarity
            resume_features, job_features = self.extract_features(resume_text, job_descriptions)
            tfidf_similarities = cosine_similarity(resume_features, job_features).flatten()
            
            # Calculate matches for each job
            matches = []
            for i, job in enumerate(jobs):
                try:
                    # TF-IDF similarity
                    tfidf_score = float(tfidf_similarities[i])
                    
                    # Skill-based matching
                    skill_score, matching_skills = self.calculate_skill_match(
                        resume_text, job.get('description', '')
                    )
                    
                    # Experience matching (assume 0 years if not provided)
                    resume_experience = 0  # This should come from resume parsing
                    exp_score = self.calculate_experience_match(
                        resume_experience, job.get('description', '')
                    )
                    
                    # Combined score using weighted average
                    combined_score = (
                        tfidf_score * 0.4 +
                        skill_score * 0.4 +
                        exp_score * 0.2
                    )
                    
                    # Ensure score is between 0 and 1
                    combined_score = max(0, min(1, combined_score))
                    
                    match_data = {
                        'job': job,
                        'match_score': round(combined_score, 3),
                        'match_percentage': round(combined_score * 100, 1),
                        'tfidf_score': round(tfidf_score, 3),
                        'skill_score': round(skill_score, 3),
                        'experience_score': round(exp_score, 3),
                        'matching_skills': matching_skills,
                        'score_breakdown': {
                            'content_similarity': round(tfidf_score, 3),
                            'skill_match': round(skill_score, 3),
                            'experience_match': round(exp_score, 3),
                            'overall': round(combined_score, 3)
                        }
                    }
                    
                    matches.append(match_data)
                    
                except Exception as e:
                    logger.error(f"Error processing job {i}: {e}")
                    continue
            
            # Sort by match score (descending)
            matches.sort(key=lambda x: x['match_score'], reverse=True)
            
            # Filter out very low matches (below 20%)
            matches = [match for match in matches if match['match_score'] >= 0.2]
            
            logger.info(f"Calculated matches for {len(matches)} jobs")
            return matches
            
        except Exception as e:
            logger.error(f"Error calculating matches: {e}")
            raise

    def calculate_enhanced_matches(self, resume_data, jobs):
        """
        Enhanced matching using structured resume data
        """
        try:
            resume_text = resume_data.get('full_text', '')
            resume_skills = resume_data.get('skills', [])
            resume_experience = resume_data.get('experience_years', 0)
            
            matches = []
            
            # Extract job descriptions for TF-IDF
            job_descriptions = [job.get('description', '') for job in jobs]
            resume_features, job_features = self.extract_features(resume_text, job_descriptions)
            tfidf_similarities = cosine_similarity(resume_features, job_features).flatten()
            
            for i, job in enumerate(jobs):
                try:
                    job_description = job.get('description', '')
                    
                    # 1. TF-IDF Content Similarity
                    content_score = float(tfidf_similarities[i])
                    
                    # 2. Skill Overlap Score
                    skill_score, matching_skills = self.calculate_skill_match(resume_text, job_description)
                    
                    # 3. Experience Match Score
                    exp_score = self.calculate_experience_match(resume_experience, job_description)
                    
                    # 4. Title Relevance (if job title matches search intent)
                    title_score = self.calculate_title_relevance(
                        resume_skills, job.get('title', '')
                    )
                    
                    # 5. Company Reputation Boost (simple heuristic)
                    company_score = self.calculate_company_score(job.get('company', ''))
                    
                    # Weighted combination
                    final_score = (
                        content_score * 0.25 +
                        skill_score * 0.35 +
                        exp_score * 0.20 +
                        title_score * 0.15 +
                        company_score * 0.05
                    )
                    
                    # Ensure score is between 0 and 1
                    final_score = max(0, min(1, final_score))
                    
                    # Find missing skills
                    job_skills = self.extract_job_skills(job_description)
                    missing_skills = [skill for skill in job_skills if skill not in resume_skills]
                    
                    match_data = {
                        'job': job,
                        'match_score': round(final_score, 3),
                        'match_percentage': round(final_score * 100, 1),
                        'matching_skills': matching_skills,
                        'missing_skills': missing_skills[:10],  # Limit to top 10
                        'score_breakdown': {
                            'content_similarity': round(content_score, 3),
                            'skill_overlap': round(skill_score, 3),
                            'experience_match': round(exp_score, 3),
                            'title_relevance': round(title_score, 3),
                            'company_reputation': round(company_score, 3),
                            'overall': round(final_score, 3)
                        },
                        'recommendation_reason': self.generate_recommendation_reason(
                            final_score, matching_skills, missing_skills
                        )
                    }
                    
                    matches.append(match_data)
                    
                except Exception as e:
                    logger.error(f"Error processing job {i}: {e}")
                    continue
            
            # Sort by match score
            matches.sort(key=lambda x: x['match_score'], reverse=True)
            
            # Filter matches above threshold
            matches = [match for match in matches if match['match_score'] >= 0.3]
            
            return matches
            
        except Exception as e:
            logger.error(f"Error in enhanced matching: {e}")
            raise

    def calculate_title_relevance(self, resume_skills, job_title):
        """Calculate how relevant the job title is to resume skills"""
        if not job_title:
            return 0.5
        
        title_lower = job_title.lower()
        skill_matches = 0
        
        for skill in resume_skills:
            if skill.lower() in title_lower:
                skill_matches += 1
        
        # Normalize by number of skills
        if len(resume_skills) > 0:
            return min(1.0, skill_matches / len(resume_skills) * 2)
        return 0.5

    def calculate_company_score(self, company_name):
        """Simple company reputation score"""
        top_companies = [
            'google', 'microsoft', 'amazon', 'apple', 'meta', 'netflix',
            'adobe', 'salesforce', 'uber', 'airbnb', 'spotify'
        ]
        
        if company_name.lower() in top_companies:
            return 1.0
        return 0.8  # Default score for other companies

    def extract_job_skills(self, job_description):
        """Extract skills mentioned in job description"""
        job_lower = job_description.lower()
        found_skills = []
        
        for category_data in self.skill_categories.values():
            for skill in category_data['skills']:
                if skill.lower() in job_lower:
                    found_skills.append(skill)
        
        return found_skills

    def generate_recommendation_reason(self, score, matching_skills, missing_skills):
        """Generate human-readable recommendation reason"""
        if score >= 0.8:
            return f"Excellent match! You have {len(matching_skills)} relevant skills."
        elif score >= 0.6:
            return f"Good match with {len(matching_skills)} matching skills. Consider learning {missing_skills[:3] if missing_skills else []}."
        elif score >= 0.4:
            return f"Moderate match. Focus on developing {missing_skills[:3] if missing_skills else []} skills."
        else:
            return f"Lower match. Significant skill gap in {missing_skills[:5] if missing_skills else []}."

if __name__ == "__main__":
    # Test the ConvFM model
    model = ConvFMModel()
    print("ConvFM Model initialized successfully!")
    print(f"Skill categories: {list(model.skill_categories.keys())}")
    print("Ready for resume-job matching!")
