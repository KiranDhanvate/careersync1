"""
Improved Matching Engine with Role Validation
Prevents incorrect high scores for mismatched roles (e.g., Java dev → ML job)
"""

import re
import logging
from typing import Dict, List, Set, Tuple
from difflib import SequenceMatcher

logger = logging.getLogger(__name__)


class ImprovedMatchingEngine:
    def __init__(self, openai_api_key=None):
        self.openai_api_key = openai_api_key
        
        # Define role families and their core skills
        self.role_families = {
            'Backend Developer': {
                'keywords': ['backend', 'api', 'server', 'microservices'],
                'core_skills': ['java', 'python', 'node.js', 'spring', 'django', 'flask', 'rest api', 'sql', 'postgresql', 'mysql']
            },
            'Frontend Developer': {
                'keywords': ['frontend', 'ui', 'user interface'],
                'core_skills': ['react', 'angular', 'vue', 'javascript', 'typescript', 'html', 'css', 'webpack']
            },
            'Full Stack Developer': {
                'keywords': ['full stack', 'fullstack', 'full-stack'],
                'core_skills': ['react', 'node.js', 'javascript', 'python', 'java', 'sql', 'mongodb', 'rest api']
            },
            'Java Developer': {
                'keywords': ['java developer', 'java engineer'],
                'core_skills': ['java', 'spring', 'spring boot', 'hibernate', 'maven', 'junit', 'jsp']
            },
            'Python Developer': {
                'keywords': ['python developer', 'python engineer'],
                'core_skills': ['python', 'django', 'flask', 'fastapi', 'pandas', 'pytest', 'sqlalchemy']
            },
            'ML Engineer': {
                'keywords': ['machine learning', 'ml engineer', 'ai engineer', 'data scientist'],
                'core_skills': ['python', 'tensorflow', 'pytorch', 'scikit-learn', 'pandas', 'numpy', 'machine learning', 'deep learning']
            },
            'Data Engineer': {
                'keywords': ['data engineer', 'data pipeline', 'etl'],
                'core_skills': ['python', 'sql', 'spark', 'airflow', 'kafka', 'hadoop', 'data warehouse', 'etl']
            },
            'DevOps Engineer': {
                'keywords': ['devops', 'sre', 'site reliability'],
                'core_skills': ['aws', 'azure', 'docker', 'kubernetes', 'jenkins', 'terraform', 'ansible', 'linux']
            },
            'Mobile Developer': {
                'keywords': ['android', 'ios', 'mobile'],
                'core_skills': ['kotlin', 'swift', 'react native', 'flutter', 'android', 'ios']
            }
        }
        
        # All technical skills database
        self.all_skills = {
            # Programming Languages
            'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'php', 
            'ruby', 'go', 'rust', 'swift', 'kotlin', 'scala', 'r',
            
            # Web Frameworks
            'react', 'angular', 'vue', 'node.js', 'django', 'flask', 'fastapi',
            'spring boot', 'spring', 'express', 'laravel', 'rails',
            
            # Databases
            'mysql', 'postgresql', 'mongodb', 'redis', 'oracle', 'elasticsearch',
            'sqlite', 'cassandra', 'dynamodb', 'sql',
            
            # ML/AI
            'tensorflow', 'pytorch', 'scikit-learn', 'pandas', 'numpy',
            'machine learning', 'deep learning', 'nlp', 'computer vision', 'keras',
            
            # Cloud & DevOps
            'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'git',
            'terraform', 'ansible', 'ci/cd', 'linux',
            
            # Mobile
            'android', 'ios', 'react native', 'flutter',
            
            # Data Engineering
            'spark', 'hadoop', 'airflow', 'kafka', 'etl', 'data warehouse',
            
            # Other
            'rest api', 'graphql', 'microservices', 'agile', 'scrum'
        }

    def classify_job_role(self, job_title: str, job_description: str) -> Tuple[str, float]:
        """Classify what role family this job belongs to"""
        text = (job_title + ' ' + job_description).lower()
        
        role_scores = {}
        for role, config in self.role_families.items():
            score = 0
            
            # Check title keywords
            for keyword in config['keywords']:
                if keyword in job_title.lower():
                    score += 10  # Strong weight for title match
                if keyword in job_description.lower():
                    score += 2
            
            # Check core skills presence
            for skill in config['core_skills']:
                if skill in text:
                    score += 1
            
            role_scores[role] = score
        
        if not role_scores or max(role_scores.values()) == 0:
            return 'General Developer', 0.5
        
        best_role = max(role_scores, key=role_scores.get)
        max_score = role_scores[best_role]
        
        # Normalize confidence
        confidence = min(max_score / 15, 1.0)  # 15+ points = 100% confidence
        
        return best_role, confidence

    def classify_candidate_role(self, resume_text: str, resume_skills: Set[str]) -> Tuple[str, float]:
        """Classify candidate's primary role based on resume"""
        text = resume_text.lower()
        
        role_scores = {}
        for role, config in self.role_families.items():
            score = 0
            
            # Check keywords in resume
            for keyword in config['keywords']:
                score += text.count(keyword) * 3
            
            # Check skill overlap
            resume_skills_lower = {s.lower() for s in resume_skills}
            core_skills_set = set(config['core_skills'])
            overlap = resume_skills_lower & core_skills_set
            score += len(overlap) * 2
            
            role_scores[role] = score
        
        if not role_scores or max(role_scores.values()) == 0:
            return 'General Developer', 0.5
        
        best_role = max(role_scores, key=role_scores.get)
        max_score = role_scores[best_role]
        
        confidence = min(max_score / 10, 1.0)
        
        return best_role, confidence

    def check_role_compatibility(self, candidate_role: str, job_role: str) -> float:
        """
        Check if candidate's role is compatible with job role
        Returns compatibility score (0.0 to 1.0)
        """
        # Exact match
        if candidate_role == job_role:
            return 1.0
        
        # Define compatibility matrix
        compatibility_map = {
            'Java Developer': {
                'Backend Developer': 0.9,
                'Full Stack Developer': 0.7,
                'DevOps Engineer': 0.4,
                'ML Engineer': 0.2,  # Low compatibility
                'Data Engineer': 0.3,
                'Frontend Developer': 0.2,
                'Mobile Developer': 0.3
            },
            'Python Developer': {
                'Backend Developer': 0.9,
                'Full Stack Developer': 0.8,
                'ML Engineer': 0.7,
                'Data Engineer': 0.8,
                'DevOps Engineer': 0.6,
                'Frontend Developer': 0.3,
                'Mobile Developer': 0.2
            },
            'ML Engineer': {
                'Data Engineer': 0.7,
                'Python Developer': 0.6,
                'Backend Developer': 0.4,
                'Full Stack Developer': 0.3,
                'Java Developer': 0.2,  # Low compatibility
                'DevOps Engineer': 0.3,
                'Frontend Developer': 0.1
            },
            'Frontend Developer': {
                'Full Stack Developer': 0.8,
                'Backend Developer': 0.4,
                'Mobile Developer': 0.5,
                'Python Developer': 0.3,
                'Java Developer': 0.2,
                'ML Engineer': 0.1,
                'DevOps Engineer': 0.2
            },
            'Full Stack Developer': {
                'Backend Developer': 0.9,
                'Frontend Developer': 0.9,
                'Python Developer': 0.8,
                'Java Developer': 0.7,
                'DevOps Engineer': 0.6,
                'Mobile Developer': 0.5,
                'Data Engineer': 0.5,
                'ML Engineer': 0.4
            },
            'DevOps Engineer': {
                'Backend Developer': 0.6,
                'Full Stack Developer': 0.5,
                'Data Engineer': 0.6,
                'Python Developer': 0.5,
                'Java Developer': 0.4,
                'ML Engineer': 0.3,
                'Frontend Developer': 0.2
            },
            'Data Engineer': {
                'ML Engineer': 0.8,
                'Python Developer': 0.7,
                'Backend Developer': 0.6,
                'DevOps Engineer': 0.5,
                'Full Stack Developer': 0.4,
                'Java Developer': 0.3,
                'Frontend Developer': 0.1
            },
            'Mobile Developer': {
                'Frontend Developer': 0.6,
                'Full Stack Developer': 0.5,
                'Backend Developer': 0.3,
                'Python Developer': 0.2,
                'Java Developer': 0.3,
                'ML Engineer': 0.1,
                'DevOps Engineer': 0.2
            }
        }
        
        # Check compatibility
        if candidate_role in compatibility_map:
            return compatibility_map[candidate_role].get(job_role, 0.3)
        
        # Default low compatibility for unknown roles
        return 0.4

    def extract_skills_from_text(self, text: str) -> Set[str]:
        """Extract skills from text"""
        text_lower = ' ' + text.lower() + ' '
        found_skills = set()
        
        for skill in self.all_skills:
            pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, text_lower):
                found_skills.add(skill.title())
        
        return found_skills

    def calculate_skill_overlap(self, resume_skills: Set[str], job_skills: Set[str]) -> Dict:
        """Calculate detailed skill overlap"""
        resume_lower = {s.lower() for s in resume_skills}
        job_lower = {s.lower() for s in job_skills}
        
        matching = resume_lower & job_lower
        missing = job_lower - resume_lower
        
        if not job_lower:
            return {
                'matching_skills': [],
                'missing_skills': [],
                'match_percentage': 0,
                'total_required': 0,
                'total_matched': 0
            }
        
        match_pct = (len(matching) / len(job_lower)) * 100
        
        return {
            'matching_skills': sorted([s.title() for s in matching]),
            'missing_skills': sorted([s.title() for s in missing]),
            'match_percentage': round(match_pct, 1),
            'total_required': len(job_lower),
            'total_matched': len(matching)
        }

    def calculate_weighted_score(self, role_compatibility: float, skill_match_pct: float,
                                 experience_match: float, title_relevance: float) -> float:
        """
        Calculate final weighted score with role compatibility as primary factor
        
        This prevents Java devs from matching ML jobs with 95% scores
        """
        # Role compatibility is PRIMARY factor (50% weight)
        # If roles don't match, max score is limited
        role_weight = 0.50
        skill_weight = 0.30
        experience_weight = 0.15
        title_weight = 0.05
        
        # Calculate weighted score
        weighted_score = (
            role_compatibility * role_weight * 100 +
            skill_match_pct * skill_weight +
            experience_match * experience_weight * 100 +
            title_relevance * title_weight * 100
        )
        
        # Apply role compatibility ceiling
        # If role compatibility is low, cap the maximum possible score
        if role_compatibility < 0.5:
            max_possible = role_compatibility * 100 + 20  # Max 20% bonus from other factors
            weighted_score = min(weighted_score, max_possible)
        
        return min(weighted_score, 100)

    def match_jobs(self, resume_text: str, job_title_filter: str, scraped_jobs: List[Dict]) -> List[Dict]:
        """Match jobs with role validation"""
        # Extract resume skills
        resume_skills = self.extract_skills_from_text(resume_text)
        
        # Classify candidate
        candidate_role, candidate_confidence = self.classify_candidate_role(resume_text, resume_skills)
        
        logger.info(f"Candidate classified as: {candidate_role} (confidence: {candidate_confidence:.2f})")
        
        matched_jobs = []
        
        for job in scraped_jobs:
            job_description = job.get('description', '')
            job_title = job.get('title', '')
            
            # Skip if no description
            if not job_description:
                continue
            
            # Classify job role
            job_role, job_confidence = self.classify_job_role(job_title, job_description)
            
            # Check role compatibility (KEY STEP - prevents wrong matches)
            role_compatibility = self.check_role_compatibility(candidate_role, job_role)
            
            # If roles are completely incompatible, skip or heavily penalize
            if role_compatibility < 0.2:
                logger.debug(f"Skipping {job_title}: Low role compatibility ({role_compatibility:.2f})")
                continue
            
            # Extract job skills
            job_skills = self.extract_skills_from_text(job_description)
            
            # Calculate skill overlap
            skill_overlap = self.calculate_skill_overlap(resume_skills, job_skills)
            
            # Calculate experience match
            experience_match = self._calculate_experience_match(
                job_description,
                self._extract_experience(resume_text)
            )
            
            # Calculate title relevance
            title_relevance = self._calculate_title_similarity(job_title_filter, job_title)
            
            # Calculate weighted final score (with role validation)
            final_score = self.calculate_weighted_score(
                role_compatibility,
                skill_overlap['match_percentage'],
                experience_match,
                title_relevance
            )
            
            # Only include if score is reasonable
            if final_score >= 20:  # Minimum 20% match
                matched_jobs.append({
                    **job,
                    'match_percentage': round(final_score, 1),
                    'relevance_score': final_score,
                    'role_compatibility': round(role_compatibility * 100, 1),
                    'candidate_role': candidate_role,
                    'job_role': job_role,
                    'skill_match_data': skill_overlap,
                    'matched_keywords': skill_overlap['matching_skills'],
                    'missing_keywords': skill_overlap['missing_skills'],
                    'match_reason': 'role_validated_matching',
                    'score_breakdown': {
                        'role_compatibility': round(role_compatibility * 100, 1),
                        'skill_match': round(skill_overlap['match_percentage'], 1),
                        'experience_match': round(experience_match * 100, 1),
                        'title_relevance': round(title_relevance * 100, 1),
                        'overall': round(final_score, 1)
                    },
                    'validation_info': {
                        'candidate_role': candidate_role,
                        'job_role': job_role,
                        'roles_compatible': role_compatibility >= 0.5
                    }
                })
        
        # Sort by match score
        matched_jobs.sort(key=lambda x: x['relevance_score'], reverse=True)
        
        return matched_jobs[:30]

    def process_recommendation_request(self, resume_text: str, job_title: str,
                                      scraped_jobs: List[Dict], location: str = None) -> Dict:
        """Main processing function with role validation"""
        try:
            # Extract resume skills
            resume_skills = self.extract_skills_from_text(resume_text)
            
            # Classify candidate
            candidate_role, candidate_confidence = self.classify_candidate_role(resume_text, resume_skills)
            
            # Match jobs
            matched_jobs = []
            if scraped_jobs:
                matched_jobs = self.match_jobs(resume_text, job_title, scraped_jobs)
            
            # Calculate quality metrics
            quality_metrics = {
                'avg_match_score': sum(j['match_percentage'] for j in matched_jobs) / len(matched_jobs) if matched_jobs else 0,
                'high_confidence_matches': len([j for j in matched_jobs if j['match_percentage'] >= 70]),
                'role_compatible_jobs': len([j for j in matched_jobs if j.get('role_compatibility', 0) >= 50]),
                'total_matches': len(matched_jobs)
            }
            
            return {
                'success': True,
                'candidate_profile': {
                    'category': candidate_role,
                    'skills': sorted(list(resume_skills)),
                    'tech_stack': sorted(list(resume_skills))[:10],
                    'experience_years': self._extract_experience(resume_text),
                    'role_confidence': round(candidate_confidence * 100, 1)
                },
                'matched_jobs': matched_jobs,
                'total_jobs_found': len(matched_jobs),
                'total_jobs_scraped': len(scraped_jobs),
                'quality_metrics': quality_metrics,
                'matching_strategy': {
                    'primary_filter': 'role_validated_matching',
                    'job_title_used': job_title,
                    'category_used': candidate_role,
                    'role_validation_enabled': True
                }
            }
            
        except Exception as e:
            logger.error(f"Error in recommendation processing: {e}", exc_info=True)
            return {
                'success': False,
                'error': str(e),
                'candidate_profile': {'category': 'Unknown'},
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
        """Calculate experience match score (0.0 to 1.0)"""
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
                    required_exp = int(matches[0][0])
                else:
                    required_exp = int(matches[0])
                break
        
        if required_exp == 0:
            return 0.8
        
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

    def _calculate_title_similarity(self, search_title: str, job_title: str) -> float:
        """Calculate title similarity score"""
        if not search_title:
            return 0.5
        
        # Use SequenceMatcher for fuzzy matching
        similarity = SequenceMatcher(None, search_title.lower(), job_title.lower()).ratio()
        
        return similarity