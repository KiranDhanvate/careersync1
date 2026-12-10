"""
Job Role Recommendation Engine for CareerSync
Generates relevant job role recommendations based on profile category and resume content
"""

import logging

logger = logging.getLogger(__name__)

class JobRoleRecommender:
    def __init__(self):
        # Job role recommendations mapped to profile categories
        self.job_recommendations = {
            'Java Developer': {
                'primary_roles': [
                    'Java Developer',
                    'Senior Java Developer',
                    'Java Software Engineer',
                    'Backend Java Developer',
                    'Java Full Stack Developer'
                ],
                'related_roles': [
                    'Spring Boot Developer',
                    'Microservices Developer',
                    'Java Architect',
                    'Enterprise Java Developer',
                    'Java Team Lead'
                ],
                'growth_roles': [
                    'Technical Lead - Java',
                    'Java Solutions Architect',
                    'Principal Java Engineer',
                    'Java Development Manager'
                ]
            },
            'Python Developer': {
                'primary_roles': [
                    'Python Developer',
                    'Senior Python Developer',
                    'Python Software Engineer',
                    'Backend Python Developer',
                    'Python Full Stack Developer'
                ],
                'related_roles': [
                    'Django Developer',
                    'Flask Developer',
                    'FastAPI Developer',
                    'Python Automation Engineer',
                    'Python Data Engineer'
                ],
                'growth_roles': [
                    'Technical Lead - Python',
                    'Python Solutions Architect',
                    'Principal Python Engineer',
                    'Python Development Manager'
                ]
            },
            'Full Stack Developer': {
                'primary_roles': [
                    'Full Stack Developer',
                    'Senior Full Stack Developer',
                    'Full Stack Engineer',
                    'MEAN Stack Developer',
                    'MERN Stack Developer'
                ],
                'related_roles': [
                    'Frontend Developer',
                    'Backend Developer',
                    'Web Developer',
                    'JavaScript Developer',
                    'React Developer'
                ],
                'growth_roles': [
                    'Technical Lead - Full Stack',
                    'Full Stack Architect',
                    'Principal Full Stack Engineer',
                    'Engineering Manager'
                ]
            },
            'Backend Engineer': {
                'primary_roles': [
                    'Backend Developer',
                    'Senior Backend Developer',
                    'Backend Engineer',
                    'API Developer',
                    'Server-side Developer'
                ],
                'related_roles': [
                    'Microservices Developer',
                    'Database Developer',
                    'System Engineer',
                    'Cloud Backend Developer',
                    'REST API Developer'
                ],
                'growth_roles': [
                    'Technical Lead - Backend',
                    'Backend Architect',
                    'Principal Backend Engineer',
                    'Platform Engineer'
                ]
            },
            'Frontend Engineer': {
                'primary_roles': [
                    'Frontend Developer',
                    'Senior Frontend Developer',
                    'Frontend Engineer',
                    'React Developer',
                    'Angular Developer'
                ],
                'related_roles': [
                    'UI Developer',
                    'JavaScript Developer',
                    'Vue.js Developer',
                    'Web Developer',
                    'Mobile Web Developer'
                ],
                'growth_roles': [
                    'Technical Lead - Frontend',
                    'Frontend Architect',
                    'Principal Frontend Engineer',
                    'UI/UX Engineer'
                ]
            },
            'AI/ML Engineer': {
                'primary_roles': [
                    'Machine Learning Engineer',
                    'AI Engineer',
                    'Data Scientist',
                    'ML Engineer',
                    'Deep Learning Engineer'
                ],
                'related_roles': [
                    'Computer Vision Engineer',
                    'NLP Engineer',
                    'MLOps Engineer',
                    'Research Scientist',
                    'AI Research Engineer'
                ],
                'growth_roles': [
                    'Senior ML Engineer',
                    'Principal Data Scientist',
                    'AI/ML Architect',
                    'Head of AI/ML'
                ]
            },
            'Data Engineer': {
                'primary_roles': [
                    'Data Engineer',
                    'Senior Data Engineer',
                    'Big Data Engineer',
                    'ETL Developer',
                    'Data Pipeline Engineer'
                ],
                'related_roles': [
                    'Data Analyst',
                    'Business Intelligence Developer',
                    'Data Warehouse Engineer',
                    'Analytics Engineer',
                    'Data Platform Engineer'
                ],
                'growth_roles': [
                    'Principal Data Engineer',
                    'Data Architecture Lead',
                    'Head of Data Engineering',
                    'Data Engineering Manager'
                ]
            },
            'DevOps/Cloud Engineer': {
                'primary_roles': [
                    'DevOps Engineer',
                    'Cloud Engineer',
                    'Site Reliability Engineer',
                    'Infrastructure Engineer',
                    'Platform Engineer'
                ],
                'related_roles': [
                    'AWS Engineer',
                    'Azure Engineer',
                    'Kubernetes Engineer',
                    'CI/CD Engineer',
                    'Automation Engineer'
                ],
                'growth_roles': [
                    'Senior DevOps Engineer',
                    'Principal Cloud Architect',
                    'DevOps Team Lead',
                    'Infrastructure Manager'
                ]
            },
            'Mobile App Developer': {
                'primary_roles': [
                    'Mobile App Developer',
                    'Android Developer',
                    'iOS Developer',
                    'React Native Developer',
                    'Flutter Developer'
                ],
                'related_roles': [
                    'Mobile UI/UX Developer',
                    'Cross-platform Developer',
                    'Mobile Game Developer',
                    'Hybrid App Developer',
                    'Mobile Backend Developer'
                ],
                'growth_roles': [
                    'Senior Mobile Developer',
                    'Mobile Architect',
                    'Mobile Team Lead',
                    'Mobile Development Manager'
                ]
            },
            'QA/Automation Engineer': {
                'primary_roles': [
                    'QA Engineer',
                    'Test Automation Engineer',
                    'Software Tester',
                    'Quality Assurance Engineer',
                    'SDET'
                ],
                'related_roles': [
                    'Performance Test Engineer',
                    'Security Test Engineer',
                    'Mobile Test Engineer',
                    'API Test Engineer',
                    'Test Lead'
                ],
                'growth_roles': [
                    'Senior QA Engineer',
                    'QA Architect',
                    'Test Manager',
                    'Quality Engineering Manager'
                ]
            },
            'Cybersecurity Analyst': {
                'primary_roles': [
                    'Cybersecurity Analyst',
                    'Security Engineer',
                    'Information Security Analyst',
                    'Security Consultant',
                    'Penetration Tester'
                ],
                'related_roles': [
                    'Security Architect',
                    'Incident Response Analyst',
                    'Vulnerability Assessment Analyst',
                    'Security Operations Center Analyst',
                    'Compliance Analyst'
                ],
                'growth_roles': [
                    'Senior Security Engineer',
                    'Security Architect',
                    'CISO',
                    'Security Manager'
                ]
            },
            'UI/UX': {
                'primary_roles': [
                    'UI/UX Designer',
                    'Product Designer',
                    'User Experience Designer',
                    'User Interface Designer',
                    'Interaction Designer'
                ],
                'related_roles': [
                    'Visual Designer',
                    'Web Designer',
                    'Mobile App Designer',
                    'Design System Designer',
                    'Usability Analyst'
                ],
                'growth_roles': [
                    'Senior UI/UX Designer',
                    'Design Lead',
                    'Principal Designer',
                    'Head of Design'
                ]
            },
            'Business Analyst': {
                'primary_roles': [
                    'Business Analyst',
                    'Senior Business Analyst',
                    'Systems Analyst',
                    'Requirements Analyst',
                    'Process Analyst'
                ],
                'related_roles': [
                    'Product Analyst',
                    'Data Analyst',
                    'Functional Analyst',
                    'Technical Business Analyst',
                    'IT Business Analyst'
                ],
                'growth_roles': [
                    'Principal Business Analyst',
                    'Business Analysis Manager',
                    'Product Manager',
                    'Project Manager'
                ]
            },
            'General Software Developer': {
                'primary_roles': [
                    'Software Developer',
                    'Software Engineer',
                    'Application Developer',
                    'Programmer',
                    'Junior Developer'
                ],
                'related_roles': [
                    'Web Developer',
                    'Systems Developer',
                    'Application Engineer',
                    'Software Consultant',
                    'Technical Analyst'
                ],
                'growth_roles': [
                    'Senior Software Developer',
                    'Technical Lead',
                    'Software Architect',
                    'Development Manager'
                ]
            }
        }
        
        # Experience level mappings
        self.experience_levels = {
            'entry': (0, 2),
            'junior': (1, 3),
            'mid': (3, 6),
            'senior': (6, 10),
            'lead': (8, 15),
            'principal': (10, 20)
        }
        
        # Domain-specific role modifiers
        self.domain_modifiers = {
            'E-commerce': ['E-commerce', 'Retail', 'Online Shopping'],
            'Healthcare': ['Healthcare', 'Medical', 'Clinical'],
            'Finance/Banking': ['Fintech', 'Banking', 'Financial Services'],
            'Education': ['EdTech', 'E-learning', 'Educational'],
            'Gaming': ['Game', 'Gaming', 'Entertainment'],
            'Social Media': ['Social Media', 'Social Network'],
            'IoT': ['IoT', 'Embedded Systems'],
            'Blockchain': ['Blockchain', 'Cryptocurrency', 'Web3'],
            'Travel': ['Travel', 'Tourism', 'Hospitality'],
            'Logistics': ['Logistics', 'Supply Chain', 'Transportation']
        }

    def generate_recommendations(self, resume_data):
        """
        Generate job role recommendations based on resume analysis
        """
        try:
            profile_category = resume_data.get('profile_category', {})
            primary_category = profile_category.get('primary_category', 'General Software Developer')
            experience_years = resume_data.get('experience_years', 0)
            domains = resume_data.get('domains', [])
            skills = resume_data.get('skills', [])
            tech_stack = resume_data.get('tech_stack', {})
            
            logger.info(f"Generating recommendations for category: {primary_category}")
            
            # Get base recommendations for the category
            base_recommendations = self.job_recommendations.get(primary_category, 
                                                              self.job_recommendations['General Software Developer'])
            
            # Determine experience level
            experience_level = self._determine_experience_level(experience_years)
            
            # Generate role recommendations
            recommendations = {
                'primary_category': primary_category,
                'experience_level': experience_level,
                'recommended_roles': self._generate_role_list(base_recommendations, experience_level, domains),
                'skill_based_roles': self._generate_skill_based_roles(skills, tech_stack),
                'domain_specific_roles': self._generate_domain_specific_roles(primary_category, domains),
                'career_progression': self._generate_career_progression(base_recommendations, experience_level),
                'recommendations_summary': {
                    'total_roles': 0,
                    'confidence_score': profile_category.get('confidence_score', 0),
                    'match_strength': self._calculate_match_strength(resume_data)
                }
            }
            
            # Count total recommendations
            total_roles = (len(recommendations['recommended_roles']) + 
                          len(recommendations['skill_based_roles']) + 
                          len(recommendations['domain_specific_roles']))
            recommendations['recommendations_summary']['total_roles'] = total_roles
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Error generating job recommendations: {e}")
            return self._get_fallback_recommendations()

    def _determine_experience_level(self, years):
        """Determine experience level based on years of experience"""
        if years <= 2:
            return 'entry'
        elif years <= 4:
            return 'junior'
        elif years <= 7:
            return 'mid'
        elif years <= 10:
            return 'senior'
        else:
            return 'lead'

    def _generate_role_list(self, base_recommendations, experience_level, domains):
        """Generate role list based on experience level"""
        roles = []
        
        if experience_level in ['entry', 'junior']:
            roles.extend(base_recommendations['primary_roles'][:3])
            roles.extend(base_recommendations['related_roles'][:2])
        elif experience_level in ['mid', 'senior']:
            roles.extend(base_recommendations['primary_roles'])
            roles.extend(base_recommendations['related_roles'][:3])
            roles.extend(base_recommendations['growth_roles'][:2])
        else:  # lead level
            roles.extend(base_recommendations['growth_roles'])
            roles.extend(base_recommendations['related_roles'])
        
        # Add domain-specific prefixes
        if domains:
            domain_roles = []
            for role in roles[:5]:  # Apply to top 5 roles
                for domain in domains[:2]:  # Use top 2 domains
                    if domain in self.domain_modifiers:
                        for modifier in self.domain_modifiers[domain][:1]:  # Use first modifier
                            domain_roles.append(f"{modifier} {role}")
            roles.extend(domain_roles)
        
        return list(set(roles))  # Remove duplicates

    def _generate_skill_based_roles(self, skills, tech_stack):
        """Generate roles based on specific skills and tech stack"""
        skill_roles = []
        
        # Programming language specific roles
        prog_langs = tech_stack.get('programming_languages', [])
        for lang in prog_langs:
            if lang.lower() == 'python':
                skill_roles.extend(['Python Developer', 'Django Developer', 'Flask Developer'])
            elif lang.lower() == 'java':
                skill_roles.extend(['Java Developer', 'Spring Boot Developer'])
            elif lang.lower() == 'javascript':
                skill_roles.extend(['JavaScript Developer', 'Node.js Developer'])
            elif lang.lower() in ['c++', 'c#']:
                skill_roles.extend(['C++ Developer', 'C# Developer', '.NET Developer'])
        
        # Framework specific roles
        frameworks = tech_stack.get('frameworks', [])
        for framework in frameworks:
            if framework.lower() == 'react':
                skill_roles.append('React Developer')
            elif framework.lower() == 'angular':
                skill_roles.append('Angular Developer')
            elif framework.lower() == 'django':
                skill_roles.append('Django Developer')
            elif framework.lower() == 'spring':
                skill_roles.append('Spring Boot Developer')
        
        # Cloud platform specific roles
        cloud_platforms = tech_stack.get('cloud_platforms', [])
        for platform in cloud_platforms:
            if platform.lower() == 'aws':
                skill_roles.extend(['AWS Developer', 'AWS Solutions Architect'])
            elif platform.lower() == 'azure':
                skill_roles.extend(['Azure Developer', 'Azure Solutions Architect'])
            elif platform.lower() in ['gcp', 'google cloud']:
                skill_roles.extend(['GCP Developer', 'Google Cloud Engineer'])
        
        # Special skill combinations
        if any(skill.lower() in ['machine learning', 'tensorflow', 'pytorch'] for skill in skills):
            skill_roles.extend(['ML Engineer', 'Data Scientist', 'AI Engineer'])
        
        if any(skill.lower() in ['docker', 'kubernetes'] for skill in skills):
            skill_roles.extend(['DevOps Engineer', 'Container Engineer'])
        
        return list(set(skill_roles))[:10]  # Limit to 10 roles

    def _generate_domain_specific_roles(self, category, domains):
        """Generate domain-specific role variations"""
        domain_roles = []
        
        for domain in domains:
            if domain == 'E-commerce':
                domain_roles.extend([
                    f'E-commerce {category}',
                    'E-commerce Platform Developer',
                    'Online Retail Developer'
                ])
            elif domain == 'Healthcare':
                domain_roles.extend([
                    f'Healthcare {category}',
                    'Medical Software Developer',
                    'Clinical Systems Developer'
                ])
            elif domain == 'Finance/Banking':
                domain_roles.extend([
                    f'Fintech {category}',
                    'Banking Software Developer',
                    'Financial Systems Developer'
                ])
            elif domain == 'Gaming':
                domain_roles.extend([
                    f'Game {category}',
                    'Game Developer',
                    'Gaming Platform Developer'
                ])
        
        return list(set(domain_roles))[:8]  # Limit to 8 roles

    def _generate_career_progression(self, base_recommendations, current_level):
        """Generate career progression path"""
        progression = {
            'current_level_roles': [],
            'next_level_roles': [],
            'long_term_goals': []
        }
        
        if current_level == 'entry':
            progression['current_level_roles'] = base_recommendations['primary_roles'][:3]
            progression['next_level_roles'] = base_recommendations['related_roles'][:3]
            progression['long_term_goals'] = base_recommendations['growth_roles'][:2]
        elif current_level == 'junior':
            progression['current_level_roles'] = base_recommendations['primary_roles']
            progression['next_level_roles'] = base_recommendations['related_roles']
            progression['long_term_goals'] = base_recommendations['growth_roles'][:3]
        elif current_level in ['mid', 'senior']:
            progression['current_level_roles'] = base_recommendations['related_roles']
            progression['next_level_roles'] = base_recommendations['growth_roles'][:3]
            progression['long_term_goals'] = base_recommendations['growth_roles'][2:]
        else:  # lead level
            progression['current_level_roles'] = base_recommendations['growth_roles']
            progression['next_level_roles'] = base_recommendations['growth_roles'][2:]
            progression['long_term_goals'] = ['CTO', 'VP Engineering', 'Technical Director']
        
        return progression

    def _calculate_match_strength(self, resume_data):
        """Calculate overall match strength for recommendations"""
        score = 0
        
        # Profile category confidence
        profile_confidence = resume_data.get('profile_category', {}).get('confidence_score', 0)
        score += min(profile_confidence * 10, 40)  # Max 40 points
        
        # Skills count
        skills_count = len(resume_data.get('skills', []))
        score += min(skills_count * 2, 30)  # Max 30 points
        
        # Experience years
        exp_years = resume_data.get('experience_years', 0)
        score += min(exp_years * 3, 20)  # Max 20 points
        
        # Domain expertise
        domains_count = len(resume_data.get('domains', []))
        score += min(domains_count * 5, 10)  # Max 10 points
        
        return min(score, 100)  # Cap at 100

    def _get_fallback_recommendations(self):
        """Provide fallback recommendations in case of error"""
        return {
            'primary_category': 'General Software Developer',
            'experience_level': 'entry',
            'recommended_roles': [
                'Software Developer',
                'Junior Developer',
                'Web Developer',
                'Application Developer'
            ],
            'skill_based_roles': [],
            'domain_specific_roles': [],
            'career_progression': {
                'current_level_roles': ['Junior Developer', 'Software Developer'],
                'next_level_roles': ['Senior Developer', 'Full Stack Developer'],
                'long_term_goals': ['Technical Lead', 'Software Architect']
            },
            'recommendations_summary': {
                'total_roles': 4,
                'confidence_score': 0,
                'match_strength': 20
            }
        }

if __name__ == "__main__":
    # Test the recommender
    recommender = JobRoleRecommender()
    print("Job Role Recommender initialized successfully!")
    print(f"Available categories: {list(recommender.job_recommendations.keys())}")
