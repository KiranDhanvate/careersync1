"""
Enhanced ConvoFM-based Resume-Job Matching System
Implements proper conversational AI for accurate resume-job matching with role validation
"""

import json
import logging
import re
import numpy as np
from typing import Dict, List, Tuple, Optional
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class MatchingResult:
    """Structured matching result"""
    job_id: str
    overall_score: float
    role_relevance_score: float
    skill_match_score: float
    experience_match_score: float
    domain_match_score: float
    matching_skills: List[str]
    missing_critical_skills: List[str]
    role_compatibility: str  # "EXCELLENT", "GOOD", "POOR", "INCOMPATIBLE"
    recommendation_reason: str
    improvement_suggestions: List[str]

class EnhancedConvoFMatcher:
    """
    Enhanced ConvoFM-based matcher with proper role validation and semantic understanding
    """
    
    def __init__(self, api_key: Optional[str] = None):
        # API key not needed for rule-based matching
        pass
        self.tfidf_vectorizer = TfidfVectorizer(
            max_features=3000,
            stop_words='english',
            ngram_range=(1, 3),
            min_df=1,
            max_df=0.9
        )
        
        # Role categories with their core requirements
        self.role_categories = {
            'java_developer': {
                'core_skills': ['java', 'spring', 'hibernate', 'maven', 'gradle'],
                'related_skills': ['sql', 'rest api', 'microservices', 'junit'],
                'incompatible_primary_roles': ['data scientist', 'ml engineer', 'ui/ux designer']
            },
            'python_developer': {
                'core_skills': ['python', 'django', 'flask', 'fastapi'],
                'related_skills': ['sql', 'rest api', 'postgresql', 'redis'],
                'incompatible_primary_roles': ['java developer', 'c# developer', 'ios developer']
            },
            'data_scientist': {
                'core_skills': ['python', 'machine learning', 'pandas', 'numpy', 'scikit-learn'],
                'related_skills': ['tensorflow', 'pytorch', 'sql', 'statistics'],
                'incompatible_primary_roles': ['frontend developer', 'ui/ux designer', 'mobile developer']
            },
            'ml_engineer': {
                'core_skills': ['machine learning', 'python', 'tensorflow', 'pytorch', 'deep learning'],
                'related_skills': ['mlops', 'docker', 'kubernetes', 'aws', 'data engineering'],
                'incompatible_primary_roles': ['frontend developer', 'ui/ux designer', 'java developer']
            },
            'frontend_developer': {
                'core_skills': ['javascript', 'html', 'css', 'react', 'angular', 'vue'],
                'related_skills': ['typescript', 'webpack', 'sass', 'bootstrap'],
                'incompatible_primary_roles': ['data scientist', 'ml engineer', 'backend developer']
            },
            'backend_developer': {
                'core_skills': ['api development', 'database', 'server-side'],
                'related_skills': ['microservices', 'docker', 'cloud', 'sql'],
                'incompatible_primary_roles': ['frontend developer', 'ui/ux designer']
            },
            'fullstack_developer': {
                'core_skills': ['javascript', 'html', 'css', 'backend', 'frontend'],
                'related_skills': ['react', 'node.js', 'database', 'api'],
                'incompatible_primary_roles': ['data scientist', 'ml engineer']
            },
            'devops_engineer': {
                'core_skills': ['docker', 'kubernetes', 'ci/cd', 'aws', 'azure', 'gcp'],
                'related_skills': ['terraform', 'ansible', 'jenkins', 'monitoring'],
                'incompatible_primary_roles': ['frontend developer', 'ui/ux designer', 'data scientist']
            }
        }
        
        # Experience level requirements
        self.experience_requirements = {
            'junior': (0, 2),
            'mid': (2, 5),
            'senior': (5, 8),
            'lead': (8, 12),
            'principal': (10, 20)
        }

    def extract_resume_profile(self, resume_text: str) -> Dict:
        """
        Extract structured profile from resume using ConvoFM approach
        """
        try:
            # Use enhanced rule-based analysis (no OpenAI needed)
            profile = self._rule_based_resume_analysis(resume_text)
            
            return profile
            
        except Exception as e:
            logger.error(f"Error extracting resume profile: {e}")
            return self._get_default_profile()


    def _rule_based_resume_analysis(self, resume_text: str) -> Dict:
        """
        Enhanced rule-based resume analysis - comprehensive skill and experience extraction
        """
        text_lower = resume_text.lower()
        
        # Comprehensive skill extraction
        technical_skills = []
        programming_languages = []
        frameworks = []
        databases = []
        cloud_platforms = []
        domains = []
        
        # Enhanced skill keywords database
        skill_keywords = {
            'programming': [
                'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'php', 
                'ruby', 'go', 'rust', 'swift', 'kotlin', 'scala', 'r', 'matlab'
            ],
            'frameworks': [
                'react', 'angular', 'vue', 'django', 'flask', 'fastapi', 'spring', 
                'spring boot', 'express', 'laravel', 'rails', 'node.js', 'jquery'
            ],
            'databases': [
                'mysql', 'postgresql', 'mongodb', 'redis', 'oracle', 'sqlite', 
                'cassandra', 'dynamodb', 'elasticsearch', 'sql server'
            ],
            'cloud': [
                'aws', 'azure', 'gcp', 'google cloud', 'docker', 'kubernetes', 
                'jenkins', 'terraform', 'ansible'
            ],
            'ml_ai': [
                'machine learning', 'deep learning', 'tensorflow', 'pytorch', 
                'scikit-learn', 'pandas', 'numpy', 'nlp', 'computer vision'
            ],
            'web': [
                'html', 'css', 'sass', 'bootstrap', 'tailwind', 'webpack', 'git'
            ]
        }
        
        # Domain keywords
        domain_keywords = {
            'fintech': ['finance', 'banking', 'fintech', 'payment', 'trading'],
            'healthcare': ['healthcare', 'medical', 'clinical', 'hospital'],
            'ecommerce': ['e-commerce', 'ecommerce', 'retail', 'shopping'],
            'education': ['education', 'e-learning', 'academic', 'university'],
            'gaming': ['gaming', 'game', 'unity', 'unreal']
        }
        
        # Extract skills with word boundary matching for accuracy
        for category, skills in skill_keywords.items():
            for skill in skills:
                # Use word boundaries to avoid partial matches
                pattern = r'\b' + re.escape(skill.lower()) + r'\b'
                if re.search(pattern, text_lower):
                    technical_skills.append(skill.title())
                    
                    if category == 'programming':
                        programming_languages.append(skill.title())
                    elif category == 'frameworks':
                        frameworks.append(skill.title())
                    elif category == 'databases':
                        databases.append(skill.title())
                    elif category == 'cloud':
                        cloud_platforms.append(skill.title())
        
        # Extract domains
        for domain, keywords in domain_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                domains.append(domain.title())
        
        # Extract experience years with multiple patterns
        experience_years = self._extract_experience_years(text_lower)
        
        # Determine role category based on skills and content
        role_category = self._determine_role_category(text_lower, technical_skills)
        
        # Extract education level
        education_level = self._extract_education_level(text_lower)
        
        return {
            'primary_role': role_category.replace('_', ' ').title(),
            'experience_years': experience_years,
            'technical_skills': list(set(technical_skills)),
            'programming_languages': list(set(programming_languages)),
            'frameworks': list(set(frameworks)),
            'databases': list(set(databases)),
            'cloud_platforms': list(set(cloud_platforms)),
            'domains': domains,
            'education_level': education_level,
            'role_category': role_category,
            'extraction_method': 'enhanced_rule_based'
        }

    def extract_job_requirements(self, job_description: str, job_title: str) -> Dict:
        """
        Extract structured requirements from job description using enhanced rule-based analysis
        """
        try:
            # Use enhanced rule-based analysis (no OpenAI needed)
            requirements = self._rule_based_job_analysis(job_description, job_title)
            
            return requirements
            
        except Exception as e:
            logger.error(f"Error extracting job requirements: {e}")
            return self._get_default_job_requirements()

    def _rule_based_job_analysis(self, job_description: str, job_title: str) -> Dict:
        """
        Enhanced rule-based job analysis - extract requirements from job description
        """
        text_lower = job_description.lower()
        title_lower = job_title.lower()
        
        # Extract required and preferred skills
        required_skills = []
        preferred_skills = []
        programming_languages = []
        frameworks = []
        
        # Skill extraction with context awareness
        skill_patterns = {
            'programming': [
                'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'php', 
                'ruby', 'go', 'rust', 'swift', 'kotlin', 'scala'
            ],
            'frameworks': [
                'react', 'angular', 'vue', 'django', 'flask', 'fastapi', 'spring', 
                'spring boot', 'express', 'laravel', 'node.js'
            ],
            'databases': [
                'mysql', 'postgresql', 'mongodb', 'redis', 'oracle', 'sqlite'
            ],
            'cloud': [
                'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins'
            ],
            'ml_ai': [
                'machine learning', 'deep learning', 'tensorflow', 'pytorch', 
                'scikit-learn', 'pandas', 'numpy'
            ]
        }
        
        # Extract skills based on context (required vs preferred)
        for category, skills in skill_patterns.items():
            for skill in skills:
                pattern = r'\b' + re.escape(skill.lower()) + r'\b'
                if re.search(pattern, text_lower):
                    # Check if it's in a required context
                    required_contexts = ['required', 'must have', 'essential', 'mandatory', 'need']
                    preferred_contexts = ['preferred', 'nice to have', 'plus', 'bonus', 'advantage']
                    
                    skill_context = self._get_skill_context(text_lower, skill.lower())
                    
                    if any(ctx in skill_context for ctx in required_contexts):
                        required_skills.append(skill.title())
                    elif any(ctx in skill_context for ctx in preferred_contexts):
                        preferred_skills.append(skill.title())
                    else:
                        # Default to required if no clear context
                        required_skills.append(skill.title())
                    
                    if category == 'programming':
                        programming_languages.append(skill.title())
                    elif category == 'frameworks':
                        frameworks.append(skill.title())
        
        # Extract experience requirements
        experience_required = self._extract_job_experience_requirements(text_lower)
        
        # Determine role category from job title and description
        role_category = self._determine_job_role_category(title_lower, text_lower)
        
        # Extract education requirements
        education_required = self._extract_job_education_requirements(text_lower)
        
        # Extract domain/industry
        domain = self._extract_job_domain(text_lower)
        
        return {
            'role_category': role_category,
            'required_skills': list(set(required_skills)),
            'preferred_skills': list(set(preferred_skills)),
            'programming_languages': list(set(programming_languages)),
            'frameworks': list(set(frameworks)),
            'experience_required': experience_required,
            'education_required': education_required,
            'domain': domain,
            'extraction_method': 'enhanced_rule_based'
        }

    def calculate_enhanced_match(self, resume_profile: Dict, job_requirements: Dict, 
                               job_description: str) -> MatchingResult:
        """
        Calculate comprehensive match score with role validation
        """
        try:
            # 1. Role Compatibility Check (CRITICAL)
            role_compatibility, role_score = self._check_role_compatibility(
                resume_profile.get('role_category', 'other'),
                job_requirements.get('role_category', 'other')
            )
            
            # If roles are incompatible, return low score immediately
            if role_compatibility == "INCOMPATIBLE":
                return MatchingResult(
                    job_id="",
                    overall_score=0.1,
                    role_relevance_score=0.0,
                    skill_match_score=0.0,
                    experience_match_score=0.0,
                    domain_match_score=0.0,
                    matching_skills=[],
                    missing_critical_skills=job_requirements.get('required_skills', []),
                    role_compatibility=role_compatibility,
                    recommendation_reason="Role incompatibility: This position requires different core competencies",
                    improvement_suggestions=[
                        "Consider roles more aligned with your background",
                        f"Focus on {resume_profile.get('role_category', 'your current')} positions"
                    ]
                )
            
            # 2. Skill Match Analysis
            skill_match_score, matching_skills, missing_skills = self._calculate_skill_match(
                resume_profile.get('technical_skills', []),
                job_requirements.get('required_skills', []),
                job_requirements.get('preferred_skills', [])
            )
            
            # 3. Experience Match
            experience_score = self._calculate_experience_match(
                resume_profile.get('experience_years', 0),
                job_requirements.get('experience_required', {})
            )
            
            # 4. Domain Match
            domain_score = self._calculate_domain_match(
                resume_profile.get('domains', []),
                job_requirements.get('domain', '')
            )
            
            # 5. Calculate weighted overall score
            overall_score = self._calculate_weighted_score(
                role_score, skill_match_score, experience_score, domain_score
            )
            
            # 6. Generate recommendations
            recommendation_reason = self._generate_recommendation_reason(
                overall_score, role_compatibility, len(matching_skills), len(missing_skills)
            )
            
            improvement_suggestions = self._generate_improvement_suggestions(
                missing_skills, experience_score, role_compatibility
            )
            
            return MatchingResult(
                job_id="",
                overall_score=overall_score,
                role_relevance_score=role_score,
                skill_match_score=skill_match_score,
                experience_match_score=experience_score,
                domain_match_score=domain_score,
                matching_skills=matching_skills,
                missing_critical_skills=missing_skills[:5],  # Top 5 missing skills
                role_compatibility=role_compatibility,
                recommendation_reason=recommendation_reason,
                improvement_suggestions=improvement_suggestions
            )
            
        except Exception as e:
            logger.error(f"Error calculating enhanced match: {e}")
            return self._get_fallback_match_result()

    def _check_role_compatibility(self, resume_role: str, job_role: str) -> Tuple[str, float]:
        """
        Check if resume role is compatible with job role
        """
        if resume_role == job_role:
            return "EXCELLENT", 1.0
        
        # Check if roles are in incompatible categories
        resume_category = self.role_categories.get(resume_role, {})
        incompatible_roles = resume_category.get('incompatible_primary_roles', [])
        
        job_role_display = job_role.replace('_', ' ')
        if any(incompatible in job_role_display for incompatible in incompatible_roles):
            return "INCOMPATIBLE", 0.0
        
        # Check for related roles
        related_mappings = {
            'python_developer': ['backend_developer', 'fullstack_developer'],
            'java_developer': ['backend_developer', 'fullstack_developer'],
            'frontend_developer': ['fullstack_developer'],
            'backend_developer': ['fullstack_developer'],
            'data_scientist': ['ml_engineer'],
            'ml_engineer': ['data_scientist']
        }
        
        related_roles = related_mappings.get(resume_role, [])
        if job_role in related_roles:
            return "GOOD", 0.7
        
        # Default for unknown combinations
        return "POOR", 0.3

    def _calculate_skill_match(self, resume_skills: List[str], required_skills: List[str], 
                             preferred_skills: List[str]) -> Tuple[float, List[str], List[str]]:
        """
        Calculate skill match score with emphasis on required skills
        """
        resume_skills_lower = [skill.lower() for skill in resume_skills]
        required_skills_lower = [skill.lower() for skill in required_skills]
        preferred_skills_lower = [skill.lower() for skill in preferred_skills]
        
        # Find matching skills
        matching_required = [skill for skill in required_skills if skill.lower() in resume_skills_lower]
        matching_preferred = [skill for skill in preferred_skills if skill.lower() in resume_skills_lower]
        
        # Find missing critical skills
        missing_required = [skill for skill in required_skills if skill.lower() not in resume_skills_lower]
        
        # Calculate score
        required_match_ratio = len(matching_required) / len(required_skills) if required_skills else 0
        preferred_match_ratio = len(matching_preferred) / len(preferred_skills) if preferred_skills else 0
        
        # Weighted score (required skills are more important)
        skill_score = (required_match_ratio * 0.8) + (preferred_match_ratio * 0.2)
        
        all_matching = matching_required + matching_preferred
        
        return skill_score, all_matching, missing_required

    def _calculate_experience_match(self, resume_experience: int, job_experience: Dict) -> float:
        """
        Calculate experience match score
        """
        if not job_experience:
            return 0.8  # Neutral score if no experience requirement
        
        min_required = job_experience.get('min_years', 0)
        max_required = job_experience.get('max_years', 20)
        
        if resume_experience >= min_required and resume_experience <= max_required:
            return 1.0
        elif resume_experience >= min_required * 0.8:
            return 0.8
        elif resume_experience >= min_required * 0.6:
            return 0.6
        else:
            return 0.3

    def _calculate_domain_match(self, resume_domains: List[str], job_domain: str) -> float:
        """
        Calculate domain expertise match
        """
        if not job_domain or not resume_domains:
            return 0.5  # Neutral score
        
        job_domain_lower = job_domain.lower()
        resume_domains_lower = [domain.lower() for domain in resume_domains]
        
        if job_domain_lower in resume_domains_lower:
            return 1.0
        
        # Check for related domains
        domain_mappings = {
            'fintech': ['finance', 'banking'],
            'healthcare': ['medical', 'clinical'],
            'e-commerce': ['retail', 'shopping']
        }
        
        for domain in resume_domains_lower:
            related = domain_mappings.get(domain, [])
            if job_domain_lower in related or any(rel in job_domain_lower for rel in related):
                return 0.7
        
        return 0.3

    def _calculate_weighted_score(self, role_score: float, skill_score: float, 
                                experience_score: float, domain_score: float) -> float:
        """
        Calculate weighted overall score
        """
        # Weights: Role compatibility is most important
        weights = {
            'role': 0.4,      # Role compatibility is critical
            'skills': 0.35,   # Skills are very important
            'experience': 0.15, # Experience matters but less critical
            'domain': 0.1     # Domain is nice to have
        }
        
        overall_score = (
            role_score * weights['role'] +
            skill_score * weights['skills'] +
            experience_score * weights['experience'] +
            domain_score * weights['domain']
        )
        
        return round(overall_score, 3)

    def _generate_recommendation_reason(self, overall_score: float, role_compatibility: str, 
                                      matching_skills_count: int, missing_skills_count: int) -> str:
        """
        Generate human-readable recommendation reason
        """
        if overall_score >= 0.8:
            return f"Excellent match! Strong role alignment ({role_compatibility.lower()}) with {matching_skills_count} matching skills."
        elif overall_score >= 0.6:
            return f"Good match with {matching_skills_count} relevant skills. {missing_skills_count} skills to develop."
        elif overall_score >= 0.4:
            return f"Moderate match. Role compatibility: {role_compatibility.lower()}. Focus on developing {missing_skills_count} key skills."
        else:
            return f"Limited match. Consider roles more aligned with your background or develop core skills."

    def _generate_improvement_suggestions(self, missing_skills: List[str], 
                                        experience_score: float, role_compatibility: str) -> List[str]:
        """
        Generate actionable improvement suggestions
        """
        suggestions = []
        
        if role_compatibility == "INCOMPATIBLE":
            suggestions.append("Consider roles that better match your core competencies")
        elif role_compatibility == "POOR":
            suggestions.append("Build transitional skills to move into this role")
        
        if missing_skills:
            top_missing = missing_skills[:3]
            suggestions.append(f"Develop these key skills: {', '.join(top_missing)}")
        
        if experience_score < 0.6:
            suggestions.append("Gain more relevant experience through projects or internships")
        
        if not suggestions:
            suggestions.append("Continue building expertise in your current domain")
        
        return suggestions

    def _validate_extracted_profile(self, profile: Dict, resume_text: str) -> Dict:
        """
        Validate and clean extracted profile data
        """
        # Ensure required fields exist
        required_fields = ['primary_role', 'experience_years', 'technical_skills', 'role_category']
        for field in required_fields:
            if field not in profile:
                profile[field] = self._get_default_value(field)
        
        # Validate experience years
        if not isinstance(profile['experience_years'], (int, float)) or profile['experience_years'] < 0:
            profile['experience_years'] = 0
        
        # Validate skills lists
        for skill_field in ['technical_skills', 'programming_languages', 'frameworks']:
            if skill_field in profile and not isinstance(profile[skill_field], list):
                profile[skill_field] = []
        
        return profile

    def _get_default_value(self, field: str):
        """Get default value for missing fields"""
        defaults = {
            'primary_role': 'Software Developer',
            'experience_years': 0,
            'technical_skills': [],
            'role_category': 'other'
        }
        return defaults.get(field, '')

    def _extract_experience_years(self, text: str) -> int:
        """Extract experience years from text"""
        patterns = [
            r'(\d+)\+?\s*(?:years?|yrs?)\s+(?:of\s+)?experience',
            r'experience\s+(?:of\s+)?(\d+)\+?\s*(?:years?|yrs?)'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text)
            if matches:
                try:
                    return int(matches[0])
                except:
                    continue
        return 0

    def _determine_role_category(self, text: str, skills: List[str]) -> str:
        """Determine role category from text and skills"""
        skills_lower = [skill.lower() for skill in skills]
        
        # Check for specific role indicators
        if any(skill in skills_lower for skill in ['machine learning', 'tensorflow', 'pytorch']):
            return 'ml_engineer'
        elif any(skill in skills_lower for skill in ['react', 'angular', 'vue', 'frontend']):
            return 'frontend_developer'
        elif 'java' in skills_lower:
            return 'java_developer'
        elif 'python' in skills_lower:
            return 'python_developer'
        elif any(skill in skills_lower for skill in ['docker', 'kubernetes', 'devops']):
            return 'devops_engineer'
        else:
            return 'other'


    def _get_fallback_match_result(self) -> MatchingResult:
        """Get fallback match result for errors"""
        return MatchingResult(
            job_id="",
            overall_score=0.0,
            role_relevance_score=0.0,
            skill_match_score=0.0,
            experience_match_score=0.0,
            domain_match_score=0.0,
            matching_skills=[],
            missing_critical_skills=[],
            role_compatibility="INCOMPATIBLE",
            recommendation_reason="Error occurred during matching",
            improvement_suggestions=["Please try again"]
        )

if __name__ == "__main__":
    # Test the enhanced matcher
    matcher = EnhancedConvoFMatcher()
    print("Enhanced ConvoFM Matcher initialized successfully!")
    print("Features:")
    print("- Role compatibility validation")
    print("- Rule-based resume and job analysis") 
    print("- Weighted scoring with role relevance")
    print("- Accurate skill and experience matching")
    print("- No OpenAI dependency required")
