"""
Enhanced Job Analyzer for CareerSync
Provides detailed job extraction, skill matching, and resume improvement suggestions
"""

import re
import logging
from typing import Dict, List, Set, Tuple
from collections import Counter
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

logger = logging.getLogger(__name__)


class JobAnalyzer:
    """
    Advanced job analysis with detailed extraction, matching, and suggestions
    """
    
    def __init__(self):
        # Comprehensive skills database
        self.technical_skills = {
            # Programming Languages
            'Python', 'Java', 'JavaScript', 'TypeScript', 'C++', 'C#', 'C', 'PHP',
            'Ruby', 'Swift', 'Kotlin', 'Go', 'Rust', 'Scala', 'R', 'MATLAB',
            'Perl', 'Shell', 'Bash', 'PowerShell', 'Objective-C', 'Dart',
            
            # Web Technologies
            'HTML', 'CSS', 'React', 'Angular', 'Vue.js', 'Node.js', 'Django',
            'Flask', 'FastAPI', 'Spring Boot', 'Express.js', 'jQuery', 'Bootstrap',
            'Tailwind CSS', 'SASS', 'LESS', 'Webpack', 'Vite', 'Next.js', 'Nuxt.js',
            
            # Databases
            'MySQL', 'PostgreSQL', 'MongoDB', 'Redis', 'Oracle', 'Elasticsearch',
            'SQLite', 'Cassandra', 'DynamoDB', 'SQL Server', 'MariaDB', 'Neo4j',
            'CouchDB', 'Firebase', 'Supabase',
            
            # Machine Learning & AI
            'TensorFlow', 'PyTorch', 'Scikit-learn', 'Pandas', 'NumPy',
            'Machine Learning', 'Deep Learning', 'NLP', 'Computer Vision',
            'Keras', 'OpenCV', 'NLTK', 'Spark', 'Hadoop', 'MLflow', 'Hugging Face',
            'LangChain', 'LLM', 'GPT', 'BERT', 'Transformers',
            
            # Cloud & DevOps
            'AWS', 'Azure', 'GCP', 'Docker', 'Kubernetes', 'Git', 'CI/CD',
            'Jenkins', 'Terraform', 'Ansible', 'Linux', 'Unix', 'Nginx',
            'Apache', 'Microservices', 'Serverless', 'CloudFormation', 'Helm',
            
            # Data & Analytics
            'SQL', 'NoSQL', 'ETL', 'Data Warehousing', 'Big Data', 'Tableau',
            'Power BI', 'Looker', 'Apache Airflow', 'dbt', 'Snowflake',
            
            # Testing & Quality
            'Jest', 'Pytest', 'Selenium', 'Cypress', 'JUnit', 'TestNG',
            'Postman', 'JMeter', 'Unit Testing', 'Integration Testing',
            
            # Other Technologies
            'REST API', 'GraphQL', 'gRPC', 'WebSocket', 'OAuth', 'JWT',
            'Agile', 'Scrum', 'JIRA', 'Confluence', 'Android', 'iOS',
            'React Native', 'Flutter', 'Unity', 'Blockchain', 'Solidity'
        }
        
        self.soft_skills = {
            'Communication', 'Leadership', 'Teamwork', 'Problem Solving',
            'Critical Thinking', 'Adaptability', 'Time Management',
            'Collaboration', 'Creativity', 'Attention to Detail',
            'Project Management', 'Analytical Skills', 'Decision Making',
            'Conflict Resolution', 'Mentoring', 'Presentation Skills',
            'Stakeholder Management', 'Strategic Thinking', 'Innovation'
        }
        
        # Employment type patterns
        self.employment_patterns = {
            'full-time': r'\b(?:full[\s-]?time|permanent|regular)\b',
            'part-time': r'\b(?:part[\s-]?time)\b',
            'contract': r'\b(?:contract|contractor|contractual|temporary|temp)\b',
            'internship': r'\b(?:intern|internship|trainee)\b',
            'freelance': r'\b(?:freelance|freelancer)\b'
        }
        
        # Seniority level patterns
        self.seniority_patterns = {
            'Entry Level': r'\b(?:entry[\s-]?level|junior|associate|graduate|fresher)\b',
            'Mid Level': r'\b(?:mid[\s-]?level|intermediate|experienced)\b',
            'Senior Level': r'\b(?:senior|sr\.|lead|principal)\b',
            'Executive': r'\b(?:director|vp|vice[\s-]?president|chief|head\s+of|executive)\b',
            'Manager': r'\b(?:manager|management|supervisor|team[\s-]?lead)\b'
        }
        
        # Experience patterns
        self.experience_patterns = [
            r'(\d+)\+?\s*(?:to|\-)\s*(\d+)\s*(?:years?|yrs?)',
            r'(\d+)\+?\s*(?:years?|yrs?)(?:\s+of)?\s+(?:experience|exp)',
            r'minimum\s+(\d+)\s*(?:years?|yrs?)',
            r'at\s+least\s+(\d+)\s*(?:years?|yrs?)',
        ]
        
        # Education patterns
        self.education_patterns = {
            'PhD': r'\b(?:ph\.?d|doctorate|doctoral)\b',
            'Masters': r'\b(?:master[\'s]?|m\.s|m\.sc|m\.tech|m\.e|mba|m\.b\.a)\b',
            'Bachelors': r'\b(?:bachelor[\'s]?|b\.s|b\.sc|b\.tech|b\.e|undergraduate)\b',
            'Associate': r'\b(?:associate|diploma)\b'
        }

    def extract_job_details(self, job_data: Dict) -> Dict:
        """
        Extract comprehensive job details from job posting
        
        Args:
            job_data: Raw job data from scraper
            
        Returns:
            Detailed job information dictionary
        """
        description = str(job_data.get('description', ''))
        title = str(job_data.get('title', 'Unknown Position'))
        
        # Clean description
        cleaned_description = self._clean_description(description)
        
        # Extract all components
        extracted = {
            'job_title': title,
            'company_name': str(job_data.get('company', 'Unknown Company')),
            'location': self._format_location(job_data.get('location', '')),
            'employment_type': self._extract_employment_type(cleaned_description, title),
            'seniority_level': self._extract_seniority_level(cleaned_description, title),
            'salary': self._extract_salary(job_data),
            'description': cleaned_description,
            'description_sections': self._parse_description_sections(cleaned_description),
            'required_skills': {
                'technical': [],
                'soft': []
            },
            'preferred_skills': {
                'technical': [],
                'soft': []
            },
            'experience_requirements': self._extract_experience(cleaned_description),
            'education_requirements': self._extract_education(cleaned_description),
            'job_url': str(job_data.get('job_url', '')),
            'date_posted': str(job_data.get('date_posted', 'Recent'))
        }
        
        # Extract skills from description
        required_tech, preferred_tech = self._extract_technical_skills(cleaned_description)
        required_soft, preferred_soft = self._extract_soft_skills(cleaned_description)
        
        extracted['required_skills']['technical'] = required_tech
        extracted['required_skills']['soft'] = required_soft
        extracted['preferred_skills']['technical'] = preferred_tech
        extracted['preferred_skills']['soft'] = preferred_soft
        
        return extracted

    def _clean_description(self, description: str) -> str:
        """Clean and deduplicate job description"""
        if not description:
            return ""
        
        # Remove HTML tags
        description = re.sub(r'<[^>]+>', ' ', description)
        
        # Remove special characters but keep structure
        description = re.sub(r'&[a-z]+;', ' ', description)
        
        # Normalize whitespace
        description = re.sub(r'\s+', ' ', description)
        
        # Remove duplicate sentences
        sentences = re.split(r'[.!?]+', description)
        seen = set()
        unique_sentences = []
        
        for sentence in sentences:
            sentence = sentence.strip().lower()
            if sentence and len(sentence) > 20 and sentence not in seen:
                seen.add(sentence)
                unique_sentences.append(sentence)
        
        return '. '.join(unique_sentences).strip()

    def _parse_description_sections(self, description: str) -> Dict[str, str]:
        """Parse description into logical sections"""
        sections = {
            'overview': '',
            'responsibilities': '',
            'requirements': '',
            'qualifications': '',
            'benefits': ''
        }
        
        # Section headers patterns
        patterns = {
            'responsibilities': r'(?:responsibilities|duties|what you[\'ll]? do|role)',
            'requirements': r'(?:requirements|required|must have|essential)',
            'qualifications': r'(?:qualifications|preferred|nice to have|desired)',
            'benefits': r'(?:benefits|perks|we offer|compensation)'
        }
        
        text_lower = description.lower()
        
        for section, pattern in patterns.items():
            match = re.search(pattern, text_lower)
            if match:
                start = match.start()
                # Find next section or end
                end = len(description)
                for other_pattern in patterns.values():
                    other_match = re.search(other_pattern, text_lower[start+50:])
                    if other_match:
                        end = min(end, start + 50 + other_match.start())
                
                sections[section] = description[start:end].strip()
        
        # If no sections found, put everything in overview
        if not any(sections.values()):
            sections['overview'] = description[:500]
        
        return sections

    def _extract_employment_type(self, description: str, title: str) -> str:
        """Extract employment type"""
        text = (description + ' ' + title).lower()
        
        for emp_type, pattern in self.employment_patterns.items():
            if re.search(pattern, text, re.IGNORECASE):
                return emp_type.title()
        
        return 'Full-Time'  # Default

    def _extract_seniority_level(self, description: str, title: str) -> str:
        """Extract seniority level"""
        text = (description + ' ' + title).lower()
        
        for level, pattern in self.seniority_patterns.items():
            if re.search(pattern, text, re.IGNORECASE):
                return level
        
        return 'Mid Level'  # Default

    def _extract_salary(self, job_data: Dict) -> str:
        """Extract and format salary information"""
        min_amt = job_data.get('min_amount')
        max_amt = job_data.get('max_amount')
        currency = job_data.get('currency', 'USD')
        interval = job_data.get('interval', 'yearly')
        
        if min_amt and max_amt:
            try:
                min_amt = float(min_amt)
                max_amt = float(max_amt)
                return f"{currency} {min_amt:,.0f} - {max_amt:,.0f} per {interval}"
            except (ValueError, TypeError):
                pass
        
        return "Not specified"

    def _extract_technical_skills(self, description: str) -> Tuple[List[str], List[str]]:
        """Extract required and preferred technical skills"""
        text_lower = ' ' + description.lower() + ' '
        
        required = set()
        preferred = set()
        
        # Check if skill is in required or preferred section
        required_section = re.search(r'(?:required|must have|essential).*?(?:preferred|nice to have|$)', 
                                     text_lower, re.DOTALL)
        preferred_section = re.search(r'(?:preferred|nice to have|desired|bonus).*?$', 
                                      text_lower, re.DOTALL)
        
        for skill in self.technical_skills:
            pattern = r'\b' + re.escape(skill.lower()) + r'\b'
            
            if re.search(pattern, text_lower):
                # Determine if required or preferred
                if required_section and re.search(pattern, required_section.group(0)):
                    required.add(skill)
                elif preferred_section and re.search(pattern, preferred_section.group(0)):
                    preferred.add(skill)
                else:
                    # Default to required if found in general description
                    required.add(skill)
        
        return sorted(list(required)), sorted(list(preferred))

    def _extract_soft_skills(self, description: str) -> Tuple[List[str], List[str]]:
        """Extract required and preferred soft skills"""
        text_lower = ' ' + description.lower() + ' '
        
        required = set()
        preferred = set()
        
        for skill in self.soft_skills:
            pattern = r'\b' + re.escape(skill.lower()) + r'\b'
            if re.search(pattern, text_lower):
                required.add(skill)
        
        return sorted(list(required)), sorted(list(preferred))

    def _extract_experience(self, description: str) -> Dict:
        """Extract experience requirements"""
        for pattern in self.experience_patterns:
            matches = re.findall(pattern, description.lower())
            if matches:
                if isinstance(matches[0], tuple):
                    return {
                        'min_years': int(matches[0][0]),
                        'max_years': int(matches[0][1]) if len(matches[0]) > 1 else None,
                        'description': matches[0]
                    }
                else:
                    return {
                        'min_years': int(matches[0]),
                        'max_years': None,
                        'description': f"{matches[0]}+ years"
                    }
        
        return {'min_years': 0, 'max_years': None, 'description': 'Not specified'}

    def _extract_education(self, description: str) -> List[str]:
        """Extract education requirements"""
        text_lower = description.lower()
        education_levels = []
        
        for level, pattern in self.education_patterns.items():
            if re.search(pattern, text_lower):
                education_levels.append(level)
        
        return education_levels if education_levels else ['Bachelors']

    def _format_location(self, location) -> str:
        """Format location string"""
        if isinstance(location, dict):
            city = location.get('city', '')
            state = location.get('state', '')
            country = location.get('country', '')
            parts = [p for p in [city, state, country] if p]
            return ', '.join(parts) if parts else 'Not specified'
        return str(location) if location else 'Not specified'

    def match_resume_to_job(self, resume_data: Dict, job_details: Dict) -> Dict:
        """
        Perform detailed skill matching between resume and job
        
        Args:
            resume_data: Parsed resume data
            job_details: Extracted job details
            
        Returns:
            Comprehensive matching analysis
        """
        resume_text = resume_data.get('full_text', '').lower()
        resume_skills = set([s.lower() for s in resume_data.get('skills', [])])
        
        # Get job skills
        job_required_tech = set([s.lower() for s in job_details['required_skills']['technical']])
        job_required_soft = set([s.lower() for s in job_details['required_skills']['soft']])
        job_preferred_tech = set([s.lower() for s in job_details['preferred_skills']['technical']])
        job_preferred_soft = set([s.lower() for s in job_details['preferred_skills']['soft']])
        
        all_job_skills = job_required_tech | job_required_soft | job_preferred_tech | job_preferred_soft
        
        # Calculate matches
        matching_required_tech = resume_skills & job_required_tech
        matching_required_soft = resume_skills & job_required_soft
        matching_preferred_tech = resume_skills & job_preferred_tech
        matching_preferred_soft = resume_skills & job_preferred_soft
        
        missing_required_tech = job_required_tech - resume_skills
        missing_required_soft = job_required_soft - resume_skills
        missing_preferred_tech = job_preferred_tech - resume_skills
        missing_preferred_soft = job_preferred_soft - resume_skills
        
        # Calculate match percentage
        total_required = len(job_required_tech) + len(job_required_soft)
        total_matched_required = len(matching_required_tech) + len(matching_required_soft)
        
        if total_required > 0:
            required_match_pct = (total_matched_required / total_required) * 100
        else:
            required_match_pct = 0
        
        # Overall match including preferred
        total_skills = len(all_job_skills)
        total_matched = len(matching_required_tech) + len(matching_required_soft) + \
                       len(matching_preferred_tech) + len(matching_preferred_soft)
        
        overall_match_pct = (total_matched / total_skills * 100) if total_skills > 0 else 0
        
        # Content similarity using TF-IDF
        content_similarity = self._calculate_content_similarity(
            resume_text, 
            job_details['description']
        )
        
        # Experience match
        experience_match = self._calculate_experience_match(
            resume_data.get('experience_years', 0),
            job_details['experience_requirements']
        )
        
        # Education match
        education_match = self._calculate_education_match(
            resume_data.get('education_level', 'Bachelors'),
            job_details['education_requirements']
        )
        
        # Extract missing keywords from job description
        missing_keywords = self._extract_missing_keywords(resume_text, job_details['description'])
        
        return {
            'matching_skills': {
                'required_technical': sorted(list(matching_required_tech)),
                'required_soft': sorted(list(matching_required_soft)),
                'preferred_technical': sorted(list(matching_preferred_tech)),
                'preferred_soft': sorted(list(matching_preferred_soft))
            },
            'missing_skills': {
                'required_technical': sorted(list(missing_required_tech)),
                'required_soft': sorted(list(missing_required_soft)),
                'preferred_technical': sorted(list(missing_preferred_tech)),
                'preferred_soft': sorted(list(missing_preferred_soft))
            },
            'match_percentages': {
                'required_skills': round(required_match_pct, 1),
                'overall_skills': round(overall_match_pct, 1),
                'content_similarity': round(content_similarity * 100, 1),
                'experience_match': round(experience_match * 100, 1),
                'education_match': round(education_match * 100, 1)
            },
            'alignment_areas': self._identify_alignment_areas(
                matching_required_tech, matching_required_soft,
                matching_preferred_tech, matching_preferred_soft
            ),
            'weakness_areas': self._identify_weakness_areas(
                missing_required_tech, missing_required_soft
            ),
            'missing_keywords': missing_keywords[:15],  # Top 15 keywords
            'overall_assessment': self._generate_assessment(
                required_match_pct, overall_match_pct, experience_match, education_match
            )
        }

    def _calculate_content_similarity(self, resume_text: str, job_description: str) -> float:
        """Calculate TF-IDF cosine similarity"""
        try:
            vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')
            tfidf_matrix = vectorizer.fit_transform([resume_text, job_description])
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            return float(similarity)
        except:
            return 0.0

    def _calculate_experience_match(self, resume_exp: int, job_exp: Dict) -> float:
        """Calculate experience match score"""
        required_min = job_exp.get('min_years', 0)
        
        if required_min == 0:
            return 0.8  # Neutral if not specified
        
        if resume_exp >= required_min:
            return 1.0
        elif resume_exp >= required_min * 0.8:
            return 0.9
        elif resume_exp >= required_min * 0.6:
            return 0.7
        elif resume_exp >= required_min * 0.4:
            return 0.5
        else:
            return 0.3

    def _calculate_education_match(self, resume_edu: str, job_edu: List[str]) -> float:
        """Calculate education match score"""
        edu_hierarchy = {'Associate': 1, 'Bachelors': 2, 'Masters': 3, 'PhD': 4}
        
        resume_level = edu_hierarchy.get(resume_edu, 2)
        
        if not job_edu:
            return 0.8
        
        required_levels = [edu_hierarchy.get(edu, 2) for edu in job_edu]
        max_required = max(required_levels)
        
        if resume_level >= max_required:
            return 1.0
        elif resume_level == max_required - 1:
            return 0.8
        else:
            return 0.6

    def _extract_missing_keywords(self, resume_text: str, job_description: str) -> List[str]:
        """Extract important keywords missing from resume"""
        # Tokenize and count words in job description
        job_words = re.findall(r'\b[a-z]{4,}\b', job_description.lower())
        resume_words = set(re.findall(r'\b[a-z]{4,}\b', resume_text.lower()))
        
        # Filter out common words
        stop_words = {'that', 'this', 'with', 'from', 'have', 'will', 'your', 'their',
                     'about', 'would', 'there', 'which', 'when', 'where', 'been'}
        
        missing_words = [w for w in job_words if w not in resume_words and w not in stop_words]
        
        # Count frequency
        word_counts = Counter(missing_words)
        
        return [word for word, count in word_counts.most_common(20)]

    def _identify_alignment_areas(self, req_tech, req_soft, pref_tech, pref_soft) -> List[str]:
        """Identify strong alignment areas"""
        areas = []
        
        if len(req_tech) >= 3:
            areas.append(f"Strong technical skill match ({len(req_tech)} required skills)")
        
        if len(req_soft) >= 2:
            areas.append(f"Good soft skills alignment ({len(req_soft)} skills)")
        
        if len(pref_tech) >= 2:
            areas.append(f"Bonus: {len(pref_tech)} preferred technical skills")
        
        return areas if areas else ["Limited alignment - focus on building required skills"]

    def _identify_weakness_areas(self, missing_tech, missing_soft) -> List[str]:
        """Identify weakness or gap areas"""
        weaknesses = []
        
        if len(missing_tech) > 5:
            weaknesses.append(f"Significant technical skill gap ({len(missing_tech)} missing)")
        elif len(missing_tech) > 0:
            weaknesses.append(f"Some technical skills needed ({len(missing_tech)} missing)")
        
        if len(missing_soft) > 2:
            weaknesses.append(f"Soft skills could be highlighted better ({len(missing_soft)} missing)")
        
        return weaknesses if weaknesses else ["No major weaknesses identified"]

    def _generate_assessment(self, req_match: float, overall_match: float, 
                            exp_match: float, edu_match: float) -> str:
        """Generate overall assessment"""
        if req_match >= 80 and exp_match >= 0.8:
            return "Excellent match - Highly qualified for this position"
        elif req_match >= 60 and exp_match >= 0.6:
            return "Good match - Strong candidate with minor gaps"
        elif req_match >= 40:
            return "Moderate match - Some qualifications but significant gaps"
        else:
            return "Limited match - Consider building more relevant skills"

    def generate_improvement_suggestions(self, resume_data: Dict, job_details: Dict, 
                                        match_analysis: Dict) -> Dict:
        """
        Generate tailored resume improvement suggestions
        
        Args:
            resume_data: Parsed resume data
            job_details: Extracted job details
            match_analysis: Matching analysis results
            
        Returns:
            Detailed improvement suggestions
        """
        suggestions = {
            'skills_to_add': [],
            'skills_to_highlight': [],
            'resume_improvements': [],
            'keyword_optimization': [],
            'achievement_suggestions': [],
            'priority_actions': []
        }
        
        missing_req_tech = match_analysis['missing_skills']['required_technical']
        missing_req_soft = match_analysis['missing_skills']['required_soft']
        matching_tech = match_analysis['matching_skills']['required_technical']
        
        # Skills to add (prioritize required)
        if missing_req_tech:
            suggestions['skills_to_add'] = [
                f"Learn {skill} - Required by employer" for skill in missing_req_tech[:5]
            ]
        
        # Skills to highlight
        if matching_tech:
            suggestions['skills_to_highlight'] = [
                f"Emphasize {skill} experience in your resume" for skill in matching_tech[:5]
            ]
        
        # Resume line improvements
        suggestions['resume_improvements'] = self._generate_resume_improvements(
            job_details, match_analysis
        )
        
        # Keyword optimization
        missing_keywords = match_analysis.get('missing_keywords', [])
        if missing_keywords:
            suggestions['keyword_optimization'] = [
                f"Include '{keyword}' in relevant sections" for keyword in missing_keywords[:10]
            ]
        
        # Achievement suggestions
        suggestions['achievement_suggestions'] = self._generate_achievement_suggestions(
            job_details, matching_tech
        )
        
        # Priority actions
        suggestions['priority_actions'] = self._generate_priority_actions(
            match_analysis, missing_req_tech, missing_req_soft
        )
        
        return suggestions

    def _generate_resume_improvements(self, job_details: Dict, match_analysis: Dict) -> List[str]:
        """Generate specific resume improvement suggestions"""
        improvements = []
        
        job_title = job_details['job_title']
        
        # Title optimization
        improvements.append(
            f"Consider adding '{job_title}' or similar role to your objective/summary"
        )
        
        # Experience section
        exp_req = job_details['experience_requirements']
        if exp_req['min_years'] > 0:
            improvements.append(
                f"Highlight projects/experience demonstrating {exp_req['min_years']}+ years expertise"
            )
        
        # Skills section
        if match_analysis['match_percentages']['required_skills'] < 70:
            improvements.append(
                "Reorganize skills section to prioritize job-relevant technologies"
            )
        
        # Quantifiable achievements
        improvements.append(
            "Add quantifiable metrics (e.g., 'Improved performance by 40%', 'Led team of 5')"
        )
        
        return improvements

    def _generate_achievement_suggestions(self, job_details: Dict, matching_skills: List[str]) -> List[str]:
        """Generate achievement bullet point suggestions"""
        achievements = []
        
        if matching_skills:
            for skill in matching_skills[:3]:
                achievements.append(
                    f"• Developed/implemented {skill}-based solution that [quantifiable impact]"
                )
        
        achievements.extend([
            "• Led cross-functional team to deliver [project] resulting in [measurable outcome]",
            "• Optimized [process/system] reducing [metric] by [percentage]",
            "• Collaborated with [stakeholders] to achieve [business goal]"
        ])
        
        return achievements

    def _generate_priority_actions(self, match_analysis: Dict, missing_tech: List[str], 
                                   missing_soft: List[str]) -> List[str]:
        """Generate priority action items"""
        actions = []
        
        req_match = match_analysis['match_percentages']['required_skills']
        
        if req_match < 50:
            actions.append("🔴 HIGH PRIORITY: Build foundational skills before applying")
        elif req_match < 70:
            actions.append("🟡 MEDIUM PRIORITY: Address key skill gaps to improve chances")
        else:
            actions.append("🟢 READY: Strong match - focus on resume optimization")
        
        if missing_tech:
            actions.append(f"Learn top 3 missing skills: {', '.join(missing_tech[:3])}")
        
        if missing_soft:
            actions.append(f"Highlight soft skills in resume: {', '.join(missing_soft[:2])}")
        
        return actions
