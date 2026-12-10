"""
Improved Classification and Matching Engine
- Better skill extraction from job descriptions
- Accurate skill gap analysis
- Cleaner code structure
"""

import re
import logging
from typing import Dict, List, Set

logger = logging.getLogger(__name__)

class ClassificationMatchingEngine:
    def __init__(self):
        # Core skills database
        self.all_skills = {
            # Programming Languages
            'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'php', 
            'ruby', 'go', 'rust', 'swift', 'kotlin', 'scala',
            
            # Frameworks & Libraries
            'react', 'angular', 'vue', 'node.js', 'django', 'flask', 'fastapi',
            'spring boot', 'spring', 'express', 'jquery', 'bootstrap',
            
            # Databases
            'mysql', 'postgresql', 'mongodb', 'redis', 'oracle', 'elasticsearch',
            'sqlite', 'cassandra', 'dynamodb',
            
            # Cloud & DevOps
            'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'git',
            'terraform', 'ansible', 'ci/cd',
            
            # Data & ML
            'tensorflow', 'pytorch', 'pandas', 'numpy', 'scikit-learn',
            'machine learning', 'deep learning', 'data science',
            
            # Other
            'rest api', 'graphql', 'agile', 'scrum', 'microservices'
        }
        
        # Category keywords
        self.category_keywords = {
            'Python Developer': ['python', 'django', 'flask', 'fastapi', 'pandas', 'pytest'],
            'Java Developer': ['java', 'spring', 'hibernate', 'maven', 'gradle', 'jsp'],
            'Full Stack Developer': ['full stack', 'react', 'angular', 'node.js', 'vue'],
            'Frontend Developer': ['frontend', 'react', 'angular', 'vue', 'javascript'],
            'Backend Developer': ['backend', 'api', 'microservices', 'database'],
            'Data Engineer': ['data engineer', 'etl', 'spark', 'airflow', 'data pipeline'],
            'DevOps Engineer': ['devops', 'aws', 'docker', 'kubernetes', 'jenkins'],
            'ML Engineer': ['machine learning', 'tensorflow', 'pytorch', 'data science']
        }
        
        # No sample jobs - return empty if no real matches found

    def classify_candidate_profile(self, resume_text: str) -> str:
        """Classify candidate into profile category"""
        resume_lower = resume_text.lower()
        category_scores = {}
        
        for category, keywords in self.category_keywords.items():
            score = sum(resume_lower.count(keyword) for keyword in keywords)
            category_scores[category] = score
        
        best_category = max(category_scores, key=category_scores.get)
        return best_category if category_scores[best_category] > 0 else 'Other'

    def extract_skills_from_text(self, text: str) -> Set[str]:
        """Extract skills from any text (resume or job description)"""
        text_lower = ' ' + text.lower() + ' '
        found_skills = set()
        
        for skill in self.all_skills:
            # Use word boundaries for accurate matching
            pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, text_lower):
                found_skills.add(skill.title())  # Title case for display
        
        return found_skills

    def calculate_skill_match(self, resume_skills: Set[str], job_skills: Set[str]) -> Dict:
        """Calculate skill match between resume and job"""
        resume_lower = {s.lower() for s in resume_skills}
        job_lower = {s.lower() for s in job_skills}
        
        matching = resume_lower & job_lower
        missing = job_lower - resume_lower
        
        # Calculate match percentage
        match_pct = (len(matching) / len(job_lower) * 100) if job_lower else 0
        
        return {
            'matching_skills': sorted([s.title() for s in matching]),
            'missing_skills': sorted([s.title() for s in missing]),
            'match_percentage': round(match_pct, 1),
            'total_required': len(job_lower),
            'total_matched': len(matching)
        }

    def match_jobs(self, resume_text: str, job_title: str, scraped_jobs: List[Dict]) -> List[Dict]:
        """Match jobs based on skills and relevance"""
        # Extract resume skills
        resume_skills = self.extract_skills_from_text(resume_text)
        
        matched_jobs = []
        
        for job in scraped_jobs:
            # Extract job skills
            job_description = job.get('description', '')
            job_skills = self.extract_skills_from_text(job_description)
            
            if not job_skills:
                continue  # Skip jobs with no detectable skills
            
            # Calculate skill match
            skill_match = self.calculate_skill_match(resume_skills, job_skills)
            
            # Calculate experience match
            experience_match_pct = self._calculate_experience_match(
                job_description,
                self._extract_experience(resume_text)
            )
            
            # Calculate relevance score
            relevance_score = self._calculate_relevance(
                job.get('title', ''),
                job_description,
                job_title,
                skill_match['match_percentage'],
                experience_match_pct
            )
            
            # Only include jobs with meaningful skill requirements
            if skill_match['total_required'] >= 2:
                matched_jobs.append({
                    **job,
                    'match_percentage': round(relevance_score, 1),
                    'relevance_score': relevance_score,
                    'skill_match_data': skill_match,
                    'experience_match_percentage': round(experience_match_pct, 1),
                    'matched_keywords': skill_match['matching_skills'],
                    'missing_keywords': skill_match['missing_skills'],
                    'match_reason': 'skill_and_experience_based_match',
                    'score_breakdown': {
                        'skill_match': round(skill_match['match_percentage'], 1),
                        'experience_match': round(experience_match_pct, 1),
                        'overall_relevance': round(relevance_score, 1)
                    }
                })
        
        # Sort by relevance and filter low scores
        matched_jobs.sort(key=lambda x: x['relevance_score'], reverse=True)
        
        # Filter out jobs with very low relevance (below 20%)
        matched_jobs = [job for job in matched_jobs if job['relevance_score'] >= 20]
        
        return matched_jobs[:30]

    def _calculate_relevance(self, job_title: str, job_desc: str, 
                            search_title: str, skill_match_pct: float, 
                            experience_match_pct: float) -> float:
        """Calculate job relevance score based on skills and experience"""
        # Skill match is primary factor (60% weight)
        skill_score = skill_match_pct * 0.6
        
        # Experience match (25% weight)
        experience_score = experience_match_pct * 0.25
        
        # Title relevance (15% weight)
        title_score = 0
        if search_title and search_title.lower() in job_title.lower():
            title_score = 15
        elif search_title:
            # Partial title match
            words = search_title.lower().split()
            matches = sum(1 for word in words if word in job_title.lower())
            title_score = (matches / len(words)) * 10
        
        total_score = skill_score + experience_score + title_score
        return min(total_score, 100)  # Cap at 100

    def process_recommendation_request(self, resume_text: str, job_title: str,
                                      scraped_jobs: List[Dict], location: str = None) -> Dict:
        """Main processing function"""
        try:
            # Classify candidate
            candidate_category = self.classify_candidate_profile(resume_text)
            
            # Extract resume skills
            resume_skills = self.extract_skills_from_text(resume_text)
            
            # Match jobs
            matched_jobs = []
            if scraped_jobs:
                matched_jobs = self.match_jobs(resume_text, job_title, scraped_jobs)
            
            # No fallback to sample jobs - keep empty if no real matches
            if not matched_jobs:
                logger.info("No real job matches found - returning empty results")
            
            return {
                'success': True,
                'candidate_profile': {
                    'category': candidate_category,
                    'skills': sorted(list(resume_skills)),
                    'tech_stack': sorted(list(resume_skills))[:10],
                    'experience_years': self._extract_experience(resume_text),
                    'domains': []
                },
                'matched_jobs': matched_jobs,
                'total_jobs_found': len(matched_jobs),
                'total_jobs_scraped': len(scraped_jobs),
                'matching_strategy': {
                    'primary_filter': 'skill_based' if matched_jobs else 'fallback',
                    'job_title_used': job_title,
                    'category_used': candidate_category
                }
            }
            
        except Exception as e:
            logger.error(f"Error in recommendation processing: {e}")
            return {
                'success': False,
                'error': str(e),
                'candidate_profile': {'category': 'Other'},
                'matched_jobs': [],
                'total_jobs_found': 0
            }

    def _extract_experience(self, text: str) -> int:
        """Extract years of experience"""
        patterns = [
            r'(\d+)\+?\s*(?:years?|yrs?)\s+(?:of\s+)?experience',
            r'experience\s+(?:of\s+)?(\d+)\+?\s*(?:years?|yrs?)'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text.lower())
            if matches:
                try:
                    return int(matches[0])
                except:
                    continue
        return 0

    def _calculate_experience_match(self, job_description: str, resume_experience: int) -> float:
        """Calculate experience match percentage"""
        # Extract required experience from job description
        exp_patterns = [
            r'(\d+)\+?\s*(?:years?|yrs?)(?:\s+of)?\s+(?:experience|exp)',
            r'(\d+)\s*to\s*(\d+)\s*(?:years?|yrs?)',
            r'minimum\s+(\d+)\s*(?:years?|yrs?)',
            r'(\d+)\+\s*(?:years?|yrs?)'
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
            return 80.0  # Neutral score if no experience requirement found
        
        # Calculate match percentage
        if resume_experience >= required_exp:
            return 100.0
        elif resume_experience >= required_exp * 0.8:
            return 90.0
        elif resume_experience >= required_exp * 0.6:
            return 70.0
        elif resume_experience >= required_exp * 0.4:
            return 50.0
        elif resume_experience >= required_exp * 0.2:
            return 30.0
        else:
            return 10.0
