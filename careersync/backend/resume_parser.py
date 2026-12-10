"""
Resume Parser for CareerSync
Extracts text and structured data from PDF and DOCX files
"""

import os
import re
import tempfile
from werkzeug.utils import secure_filename
import logging

# PDF parsing
try:
    import PyPDF2
    import pdfplumber
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

# DOCX parsing
try:
    from docx import Document
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False

# NLP for text processing
try:
    import nltk
    from nltk.corpus import stopwords
    from nltk.tokenize import word_tokenize
    # Download required NLTK data
    try:
        nltk.data.find('tokenizers/punkt')
    except LookupError:
        nltk.download('punkt')
    try:
        nltk.data.find('corpora/stopwords')
    except LookupError:
        nltk.download('stopwords')
    NLTK_AVAILABLE = True
except ImportError:
    NLTK_AVAILABLE = False

logger = logging.getLogger(__name__)

class ResumeParser:
    def __init__(self):
        self.skills_database = [
            # Programming Languages
            'Python', 'Java', 'JavaScript', 'TypeScript', 'C++', 'C#', 'C', 'PHP',
            'Ruby', 'Swift', 'Kotlin', 'Go', 'Rust', 'Scala', 'R', 'MATLAB',
            'Perl', 'Shell', 'Bash', 'PowerShell',
            
            # Web Technologies
            'HTML', 'CSS', 'React', 'Angular', 'Vue.js', 'Node.js', 'Django',
            'Flask', 'FastAPI', 'Spring Boot', 'Express.js', 'jQuery', 'Bootstrap',
            'Tailwind CSS', 'SASS', 'LESS', 'Webpack', 'Vite',
            
            # Databases
            'MySQL', 'PostgreSQL', 'MongoDB', 'Redis', 'Oracle', 'Elasticsearch',
            'SQLite', 'Cassandra', 'DynamoDB', 'SQL Server', 'MariaDB',
            
            # Machine Learning & AI
            'TensorFlow', 'PyTorch', 'Scikit-learn', 'Pandas', 'NumPy',
            'Machine Learning', 'Deep Learning', 'NLP', 'Computer Vision',
            'Keras', 'OpenCV', 'NLTK', 'Spark', 'Hadoop', 'MLflow',
            
            # Cloud & DevOps
            'AWS', 'Azure', 'GCP', 'Docker', 'Kubernetes', 'Git', 'CI/CD',
            'Jenkins', 'Terraform', 'Ansible', 'Linux', 'Unix', 'Nginx',
            'Apache', 'Microservices', 'Serverless',
            
            # Other Technologies
            'REST API', 'GraphQL', 'Agile', 'Scrum', 'JIRA', 'Confluence',
            'Android', 'iOS', 'React Native', 'Flutter', 'Unity', 'Blockchain'
        ]
        
        self.education_keywords = [
            'bachelor', 'master', 'phd', 'doctorate', 'degree', 'university',
            'college', 'institute', 'b.tech', 'b.e', 'm.tech', 'm.e', 'mba',
            'bca', 'mca', 'b.sc', 'm.sc', 'diploma'
        ]
        
        self.experience_patterns = [
            r'(\d+)\+?\s*(?:years?|yrs?)(?:\s+of)?\s+(?:experience|exp)',
            r'(?:experience|exp)(?:\s+of)?\s+(\d+)\+?\s*(?:years?|yrs?)',
            r'(\d+)\+?\s*(?:year|yr)\s+(?:experience|exp)',
        ]
        
        # Profile categories and their indicators
        self.profile_categories = {
            'Java Developer': ['java', 'spring', 'hibernate', 'maven', 'gradle', 'jsp', 'servlet', 'jpa'],
            'Python Developer': ['python', 'django', 'flask', 'fastapi', 'pandas', 'numpy', 'pytest'],
            'Full Stack Developer': ['full stack', 'frontend', 'backend', 'react', 'angular', 'vue', 'node.js', 'express'],
            'Backend Engineer': ['backend', 'api', 'microservices', 'rest', 'graphql', 'database', 'server'],
            'Frontend Engineer': ['frontend', 'react', 'angular', 'vue.js', 'javascript', 'typescript', 'css', 'html'],
            'AI/ML Engineer': ['machine learning', 'deep learning', 'tensorflow', 'pytorch', 'scikit-learn', 'nlp', 'computer vision'],
            'Data Engineer': ['data pipeline', 'etl', 'spark', 'hadoop', 'kafka', 'airflow', 'data warehouse'],
            'DevOps/Cloud Engineer': ['devops', 'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'terraform', 'jenkins'],
            'Mobile App Developer': ['android', 'ios', 'react native', 'flutter', 'swift', 'kotlin', 'mobile'],
            'QA/Automation Engineer': ['testing', 'automation', 'selenium', 'cypress', 'junit', 'testng', 'qa'],
            'Cybersecurity Analyst': ['security', 'cybersecurity', 'penetration testing', 'vulnerability', 'firewall'],
            'UI/UX': ['ui/ux', 'user interface', 'user experience', 'figma', 'sketch', 'adobe xd', 'design'],
            'Business Analyst': ['business analyst', 'requirements', 'stakeholder', 'process improvement', 'documentation']
        }
        
        # Domain keywords
        self.domains = {
            'E-commerce': ['e-commerce', 'ecommerce', 'online shopping', 'retail', 'payment gateway'],
            'Healthcare': ['healthcare', 'medical', 'hospital', 'patient', 'clinical'],
            'Finance/Banking': ['finance', 'banking', 'fintech', 'trading', 'investment', 'insurance'],
            'Education': ['education', 'e-learning', 'lms', 'student', 'academic'],
            'Gaming': ['gaming', 'game development', 'unity', 'unreal', 'mobile games'],
            'Social Media': ['social media', 'social network', 'content management', 'community'],
            'IoT': ['iot', 'internet of things', 'sensors', 'embedded', 'arduino'],
            'Blockchain': ['blockchain', 'cryptocurrency', 'smart contracts', 'defi', 'nft'],
            'Travel': ['travel', 'booking', 'hospitality', 'tourism', 'reservation'],
            'Logistics': ['logistics', 'supply chain', 'warehouse', 'shipping', 'transportation']
        }
        
        # Certification patterns
        self.certifications = [
            'AWS Certified', 'Azure Certified', 'Google Cloud', 'PMP', 'Scrum Master',
            'CISSP', 'CISA', 'CISM', 'CompTIA', 'Oracle Certified', 'Microsoft Certified',
            'Salesforce Certified', 'Red Hat Certified', 'VMware Certified'
        ]

    def parse_resume(self, file):
        """
        Parse resume file and extract structured information
        """
        try:
            # Save uploaded file temporarily
            filename = secure_filename(file.filename)
            file_extension = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
            
            with tempfile.NamedTemporaryFile(delete=False, suffix=f'.{file_extension}') as temp_file:
                file.save(temp_file.name)
                temp_path = temp_file.name
            
            # Extract text based on file type
            if file_extension == 'pdf':
                text = self._extract_pdf_text(temp_path)
            elif file_extension in ['docx', 'doc']:
                text = self._extract_docx_text(temp_path)
            elif file_extension == 'txt':
                with open(temp_path, 'r', encoding='utf-8') as f:
                    text = f.read()
            else:
                raise ValueError(f"Unsupported file format: {file_extension}")
            
            # Clean up temporary file
            os.unlink(temp_path)
            
            if not text.strip():
                raise ValueError("No text could be extracted from the resume")
            
            # Extract structured information
            resume_data = {
                'full_text': text,
                'skills': self._extract_skills(text),
                'tech_stack': self._extract_tech_stack(text),
                'experience_years': self._extract_experience(text),
                'work_experience': self._extract_work_experience(text),
                'projects': self._extract_projects(text),
                'education': self._extract_education(text),
                'certifications': self._extract_certifications(text),
                'domains': self._extract_domains(text),
                'contact_info': self._extract_contact_info(text),
                'summary': self._generate_summary(text),
                'profile_category': self._categorize_profile(text)
            }
            
            return resume_data
            
        except Exception as e:
            logger.error(f"Error parsing resume: {e}")
            raise

    def _extract_pdf_text(self, file_path):
        """Extract text from PDF file"""
        if not PDF_AVAILABLE:
            raise ImportError("PDF parsing libraries not available. Install PyPDF2 and pdfplumber.")
        
        text = ""
        
        # Try pdfplumber first (better for complex layouts)
        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            logger.warning(f"pdfplumber failed: {e}, trying PyPDF2")
            
            # Fallback to PyPDF2
            try:
                with open(file_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page in pdf_reader.pages:
                        text += page.extract_text() + "\n"
            except Exception as e2:
                logger.error(f"PyPDF2 also failed: {e2}")
                raise ValueError("Could not extract text from PDF")
        
        return text

    def _extract_docx_text(self, file_path):
        """Extract text from DOCX file"""
        if not DOCX_AVAILABLE:
            raise ImportError("DOCX parsing library not available. Install python-docx.")
        
        try:
            doc = Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text
        except Exception as e:
            logger.error(f"Error extracting DOCX text: {e}")
            raise ValueError("Could not extract text from DOCX")

    def _extract_skills(self, text):
        """Extract skills from resume text"""
        text_lower = ' ' + text.lower() + ' '
        found_skills = []
        
        for skill in self.skills_database:
            # Create pattern to match whole words
            pattern = r'\b' + re.escape(skill.lower()) + r'\b'
            if re.search(pattern, text_lower):
                found_skills.append(skill)
        
        return sorted(list(set(found_skills)))

    def _extract_experience(self, text):
        """Extract years of experience from resume text"""
        for pattern in self.experience_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                try:
                    return int(matches[0])
                except ValueError:
                    continue
        
        # If no explicit experience mentioned, try to infer from work history
        work_sections = re.findall(r'(?:work|employment|professional)\s+(?:experience|history)', text, re.IGNORECASE)
        if work_sections:
            # Look for date ranges
            date_patterns = [
                r'(\d{4})\s*[-–]\s*(\d{4})',
                r'(\d{4})\s*[-–]\s*(?:present|current)',
            ]
            
            years = []
            for pattern in date_patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                for match in matches:
                    if len(match) == 2:
                        start_year = int(match[0])
                        end_year = int(match[1]) if match[1].isdigit() else 2024
                        years.append(end_year - start_year)
            
            if years:
                return max(years)  # Return the longest employment period
        
        return 0

    def _extract_education(self, text):
        """Extract education information from resume text"""
        text_lower = text.lower()
        education_info = {
            'degree': 'Not specified',
            'field': 'Not specified',
            'institution': 'Not specified'
        }
        
        # Detect degree level
        if any(keyword in text_lower for keyword in ['phd', 'ph.d', 'doctorate']):
            education_info['degree'] = 'PhD'
        elif any(keyword in text_lower for keyword in ['master', 'm.tech', 'm.e', 'mba', 'm.sc']):
            education_info['degree'] = 'Masters'
        elif any(keyword in text_lower for keyword in ['bachelor', 'b.tech', 'b.e', 'b.sc', 'bca']):
            education_info['degree'] = 'Bachelors'
        elif 'diploma' in text_lower:
            education_info['degree'] = 'Diploma'
        
        # Try to extract field of study
        cs_keywords = ['computer science', 'software', 'information technology', 'it', 'computer engineering']
        if any(keyword in text_lower for keyword in cs_keywords):
            education_info['field'] = 'Computer Science/IT'
        
        return education_info

    def _extract_contact_info(self, text):
        """Extract contact information from resume text"""
        contact_info = {}
        
        # Email pattern
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, text)
        if emails:
            contact_info['email'] = emails[0]
        
        # Phone pattern (Indian format)
        phone_patterns = [
            r'\+91[-\s]?\d{10}',
            r'\b\d{10}\b',
            r'\(\d{3}\)\s?\d{3}[-\s]?\d{4}'
        ]
        
        for pattern in phone_patterns:
            phones = re.findall(pattern, text)
            if phones:
                contact_info['phone'] = phones[0]
                break
        
        return contact_info

    def _generate_summary(self, text):
        """Generate a brief summary of the resume"""
        # Simple summary based on text length and key sections
        word_count = len(text.split())
        
        summary = {
            'word_count': word_count,
            'has_experience_section': bool(re.search(r'(?:experience|work|employment)', text, re.IGNORECASE)),
            'has_education_section': bool(re.search(r'(?:education|qualification|academic)', text, re.IGNORECASE)),
            'has_skills_section': bool(re.search(r'(?:skills|technical|competencies)', text, re.IGNORECASE)),
        }
        
        return summary
    
    def _extract_tech_stack(self, text):
        """Extract technology stack from resume"""
        tech_stack = {
            'programming_languages': [],
            'frameworks': [],
            'databases': [],
            'cloud_platforms': [],
            'tools': []
        }
        
        text_lower = text.lower()
        
        # Programming languages
        prog_langs = ['python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'php', 'ruby', 'go', 'rust', 'scala', 'kotlin', 'swift']
        tech_stack['programming_languages'] = [lang for lang in prog_langs if lang in text_lower]
        
        # Frameworks
        frameworks = ['react', 'angular', 'vue.js', 'django', 'flask', 'spring', 'express.js', 'laravel', 'rails']
        tech_stack['frameworks'] = [fw for fw in frameworks if fw.replace('.', '') in text_lower.replace('.', '')]
        
        # Databases
        databases = ['mysql', 'postgresql', 'mongodb', 'redis', 'oracle', 'sqlite', 'cassandra', 'dynamodb']
        tech_stack['databases'] = [db for db in databases if db in text_lower]
        
        # Cloud platforms
        cloud_platforms = ['aws', 'azure', 'gcp', 'google cloud', 'heroku', 'digitalocean']
        tech_stack['cloud_platforms'] = [cloud for cloud in cloud_platforms if cloud in text_lower]
        
        # Tools
        tools = ['docker', 'kubernetes', 'git', 'jenkins', 'terraform', 'ansible', 'jira', 'confluence']
        tech_stack['tools'] = [tool for tool in tools if tool in text_lower]
        
        return tech_stack
    
    def _extract_work_experience(self, text):
        """Extract detailed work experience information"""
        work_experience = []
        
        # Look for common work experience patterns
        experience_sections = re.split(r'(?i)(?:work experience|professional experience|employment history|experience)', text)
        
        if len(experience_sections) > 1:
            exp_text = experience_sections[1]
            
            # Split by common job separators
            job_entries = re.split(r'\n\s*\n|(?=\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec|\d{4}))', exp_text)
            
            for entry in job_entries[:5]:  # Limit to 5 most recent jobs
                if len(entry.strip()) > 50:  # Filter out short entries
                    job_info = self._parse_job_entry(entry)
                    if job_info:
                        work_experience.append(job_info)
        
        return work_experience
    
    def _parse_job_entry(self, entry):
        """Parse individual job entry"""
        lines = [line.strip() for line in entry.split('\n') if line.strip()]
        if not lines:
            return None
        
        job_info = {
            'role': '',
            'company': '',
            'duration': '',
            'responsibilities': []
        }
        
        # First few lines usually contain role and company
        for i, line in enumerate(lines[:3]):
            if any(keyword in line.lower() for keyword in ['developer', 'engineer', 'analyst', 'manager', 'lead']):
                job_info['role'] = line
            elif any(keyword in line.lower() for keyword in ['ltd', 'inc', 'corp', 'company', 'technologies']):
                job_info['company'] = line
            elif re.search(r'\d{4}|jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec', line.lower()):
                job_info['duration'] = line
        
        # Extract responsibilities (bullet points or numbered lists)
        for line in lines:
            if re.match(r'^[•·\-\*]|^\d+\.|^\w+ed\s|^\w+ing\s', line):
                job_info['responsibilities'].append(line)
        
        return job_info if job_info['role'] or job_info['company'] else None
    
    def _extract_projects(self, text):
        """Extract project information"""
        projects = []
        
        # Look for project sections
        project_sections = re.split(r'(?i)(?:projects?|personal projects?|academic projects?)', text)
        
        if len(project_sections) > 1:
            proj_text = project_sections[1]
            
            # Split by project separators
            project_entries = re.split(r'\n\s*\n|(?=\b(?:Project|Title))', proj_text)
            
            for entry in project_entries[:5]:  # Limit to 5 projects
                if len(entry.strip()) > 30:
                    project_info = self._parse_project_entry(entry)
                    if project_info:
                        projects.append(project_info)
        
        return projects
    
    def _parse_project_entry(self, entry):
        """Parse individual project entry"""
        lines = [line.strip() for line in entry.split('\n') if line.strip()]
        if not lines:
            return None
        
        project_info = {
            'name': lines[0] if lines else '',
            'description': '',
            'technologies': []
        }
        
        # Extract description and technologies
        description_lines = []
        for line in lines[1:]:
            if any(tech in line.lower() for tech in ['python', 'java', 'react', 'node', 'sql']):
                # Extract technologies from this line
                for skill in self.skills_database:
                    if skill.lower() in line.lower():
                        project_info['technologies'].append(skill)
            else:
                description_lines.append(line)
        
        project_info['description'] = ' '.join(description_lines[:2])  # First 2 lines as description
        project_info['technologies'] = list(set(project_info['technologies']))  # Remove duplicates
        
        return project_info if project_info['name'] else None
    
    def _extract_certifications(self, text):
        """Extract certifications from resume"""
        found_certifications = []
        text_lower = text.lower()
        
        for cert in self.certifications:
            if cert.lower() in text_lower:
                found_certifications.append(cert)
        
        # Look for other certification patterns
        cert_patterns = [
            r'certified\s+[\w\s]+',
            r'[\w\s]+\s+certification',
            r'[\w\s]+\s+certified'
        ]
        
        for pattern in cert_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                if len(match.strip()) > 5 and len(match.strip()) < 50:
                    found_certifications.append(match.strip())
        
        return list(set(found_certifications))  # Remove duplicates
    
    def _extract_domains(self, text):
        """Extract domain expertise from resume"""
        found_domains = []
        text_lower = text.lower()
        
        for domain, keywords in self.domains.items():
            if any(keyword in text_lower for keyword in keywords):
                found_domains.append(domain)
        
        return found_domains
    
    def _categorize_profile(self, text):
        """Categorize the candidate's profile based on resume content"""
        text_lower = text.lower()
        category_scores = {}
        
        # Calculate scores for each category
        for category, keywords in self.profile_categories.items():
            score = 0
            for keyword in keywords:
                # Count occurrences of each keyword
                count = text_lower.count(keyword)
                score += count
                
                # Bonus for exact matches
                if keyword in text_lower:
                    score += 2
            
            category_scores[category] = score
        
        # Find the category with highest score
        if category_scores:
            best_category = max(category_scores, key=category_scores.get)
            max_score = category_scores[best_category]
            
            # Only return category if score is above threshold
            if max_score >= 3:
                return {
                    'primary_category': best_category,
                    'confidence_score': max_score,
                    'all_scores': category_scores
                }
        
        return {
            'primary_category': 'General Software Developer',
            'confidence_score': 0,
            'all_scores': category_scores
        }

    def clean_text(self, text):
        """Clean and preprocess text for NLP tasks"""
        if not NLTK_AVAILABLE:
            # Basic cleaning without NLTK
            text = re.sub(r'[^\w\s]', ' ', text)
            text = re.sub(r'\s+', ' ', text)
            return text.lower().strip()
        
        # Advanced cleaning with NLTK
        try:
            # Remove special characters and digits
            text = re.sub(r'[^a-zA-Z\s]', ' ', text)
            
            # Tokenize
            tokens = word_tokenize(text.lower())
            
            # Remove stopwords
            stop_words = set(stopwords.words('english'))
            tokens = [token for token in tokens if token not in stop_words and len(token) > 2]
            
            return ' '.join(tokens)
        except Exception as e:
            logger.warning(f"NLTK processing failed: {e}, using basic cleaning")
            text = re.sub(r'[^\w\s]', ' ', text)
            text = re.sub(r'\s+', ' ', text)
            return text.lower().strip()

if __name__ == "__main__":
    # Test the parser
    parser = ResumeParser()
    print("Resume Parser initialized successfully!")
    print(f"Skills database contains {len(parser.skills_database)} skills")
    print("Available file formats: PDF, DOCX, TXT")
