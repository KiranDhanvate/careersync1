# CareerSync Backend API

Backend API for CareerSync job recommendation system with JobSpy integration and ConvFM model.

## 🚀 Features

- **JobSpy Integration**: Real job scraping from LinkedIn, Indeed, Glassdoor
- **Resume Parser**: Extract text and structured data from PDF/DOCX files
- **ConvFM Model**: Advanced job matching using TF-IDF and skill analysis
- **REST API**: Clean endpoints for frontend integration

## 📋 Prerequisites

- Python 3.8+
- pip package manager

## 🛠 Installation

1. **Install Dependencies:**
```bash
pip install -r requirements.txt
```

2. **Start the Server:**
```bash
python app.py
```

The API will be available at `http://localhost:5000`

## 📡 API Endpoints

### 1. Health Check
```http
GET /health
```

**Response:**
```json
{
    "status": "healthy",
    "message": "CareerSync API is running",
    "version": "1.0.0"
}
```

### 2. Scrape Jobs
```http
POST /scrape
Content-Type: application/json

{
    "site_name": ["linkedin", "indeed", "glassdoor"],
    "search_term": "python developer",
    "location": "pune",
    "results_wanted": 5
}
```

**Response:**
```json
{
    "success": true,
    "jobs": [
        {
            "id": 1,
            "title": "Python Developer",
            "company": "Tech Corp",
            "location": "Pune, India",
            "description": "Job description...",
            "job_url": "https://linkedin.com/jobs/view/123",
            "site": "linkedin",
            "date_posted": "2024-01-15",
            "salary": "₹8-12 LPA",
            "job_type": "Full-time"
        }
    ],
    "total_jobs": 5
}
```

### 3. Parse Resume
```http
POST /parse-resume
Content-Type: multipart/form-data

Form data:
- resume: [PDF/DOCX file]
```

**Response:**
```json
{
    "success": true,
    "resume_data": {
        "full_text": "Resume text content...",
        "skills": ["Python", "Django", "React"],
        "experience_years": 3,
        "education": {
            "degree": "Bachelors",
            "field": "Computer Science/IT"
        },
        "contact_info": {
            "email": "john@example.com",
            "phone": "+91-9876543210"
        }
    }
}
```

### 4. Match Jobs
```http
POST /match-jobs
Content-Type: application/json

{
    "resume_text": "Resume content...",
    "jobs": [
        {
            "id": 1,
            "title": "Python Developer",
            "description": "Job description...",
            "company": "Tech Corp"
        }
    ]
}
```

**Response:**
```json
{
    "success": true,
    "matches": [
        {
            "job": {...},
            "match_score": 0.85,
            "match_percentage": 85.0,
            "matching_skills": ["Python", "Django"],
            "missing_skills": ["AWS", "Docker"],
            "score_breakdown": {
                "content_similarity": 0.75,
                "skill_match": 0.90,
                "experience_match": 0.80,
                "overall": 0.85
            }
        }
    ]
}
```

### 5. Complete Recommendation Pipeline
```http
POST /recommend
Content-Type: multipart/form-data

Form data:
- resume: [PDF/DOCX file]
- search_term: "python developer"
- location: "pune"
- results_wanted: 10
- site_name: ["linkedin", "indeed"]
```

**Response:**
```json
{
    "success": true,
    "resume_data": {...},
    "job_matches": [...],
    "total_jobs_scraped": 10,
    "total_matches": 8
}
```

## 🧠 ConvFM Model

The ConvFM (Conversational Factorization Machine) model uses:

1. **Text Preprocessing**: Clean and normalize resume/job text
2. **Feature Extraction**: TF-IDF vectorization with n-grams
3. **Similarity Calculation**: Cosine similarity for content matching
4. **Skill Analysis**: Category-based skill matching with weights
5. **Experience Matching**: Years of experience vs job requirements
6. **Ranking**: Weighted combination of all factors

### Scoring Components:
- **Content Similarity (40%)**: TF-IDF cosine similarity
- **Skill Match (40%)**: Weighted skill category matching  
- **Experience Match (20%)**: Experience level compatibility

### Skill Categories:
- Programming Languages (Weight: 1.5)
- Web Development (Weight: 1.3)
- Data Science (Weight: 1.4)
- Cloud/DevOps (Weight: 1.2)
- Databases (Weight: 1.1)

## 🧪 Testing

Run the test suite:
```bash
python test_api.py
```

This will test:
- Health endpoint
- Job scraping with JobSpy
- Resume-job matching with sample data

## 📁 File Structure

```
backend/
├── app.py              # Main Flask API
├── resume_parser.py    # Resume parsing logic
├── convfm_model.py     # ConvFM matching model
├── requirements.txt    # Python dependencies
├── test_api.py         # API test suite
└── README.md          # This file
```

## 🔧 Configuration

### Environment Variables
- `FLASK_ENV`: Set to 'development' for debug mode
- `PORT`: API port (default: 5000)

### Model Parameters
Edit `convfm_model.py` to adjust:
- TF-IDF parameters (max_features, ngram_range)
- Skill category weights
- Scoring weights for different components

## 🚀 Deployment

For production deployment:

1. **Use Gunicorn:**
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

2. **Docker:**
```dockerfile
FROM python:3.9
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "app.py"]
```

## 📊 Performance

- **Resume Parsing**: ~2-5 seconds per file
- **Job Scraping**: ~10-30 seconds for 10 jobs
- **Matching**: ~1-3 seconds for 10 jobs
- **Memory Usage**: ~200-500MB depending on job count

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Add tests for new functionality
4. Submit pull request

## 📄 License

MIT License - see LICENSE file for details.
