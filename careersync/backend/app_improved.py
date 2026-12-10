"""
CareerSync Backend API - Improved Version with Enhanced ConvoFM Matching
Production-ready Flask API with accurate resume-job matching
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import sys
import os
import logging
import re
import numpy as np

# Add current directory to path
sys.path.append(os.path.dirname(__file__))

# Import modules
from resume_parser import ResumeParser
from improved_matching_engine import ImprovedMatchingEngine

# Try to import JobSpy (optional dependency)
try:
    from jobspy import scrape_jobs
    JOBSPY_AVAILABLE = True
except ImportError:
    JOBSPY_AVAILABLE = False
    logging.warning("JobSpy not available - job scraping will be limited")

app = Flask(__name__)
CORS(app)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize components
resume_parser = ResumeParser()

# Initialize improved matching engine
# Note: Add your OpenAI API key here for ConvoFM functionality
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')  # Set this environment variable
improved_matching_engine = ImprovedMatchingEngine(openai_api_key=OPENAI_API_KEY)

def safe_str(value, default=""):
    """Safely convert value to string"""
    if value is None or value == 'None' or (isinstance(value, float) and np.isnan(value)):
        return default
    return str(value).strip()

def clean_html(text):
    """Remove HTML tags from text"""
    if not text:
        return ""
    text = re.sub(r'<[^>]+>', ' ', str(text))
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def process_scraped_job(job, job_id, location):
    """Process a single scraped job"""
    return {
        'id': job_id,
        'title': safe_str(job.get('title'), 'Unknown Position'),
        'company': safe_str(job.get('company'), 'Unknown Company'),
        'location': safe_str(job.get('location')) or location,
        'description': clean_html(job.get('description')),
        'job_url': safe_str(job.get('job_url')),
        'site': safe_str(job.get('site', 'unknown')),
        'salary': format_salary(job),
        'job_type': safe_str(job.get('job_type'), 'Full-time'),
        'experience': safe_str(job.get('job_level') or job.get('experience_range')),
        'date_posted': safe_str(job.get('date_posted'), 'Recent')
    }

def format_salary(job):
    """Format salary information"""
    min_amt = job.get('min_amount')
    max_amt = job.get('max_amount')
    
    if min_amt and max_amt:
        try:
            currency = safe_str(job.get('currency', 'INR'))
            interval = safe_str(job.get('interval', 'yearly'))
            return f"{currency} {float(min_amt):,.0f} - {float(max_amt):,.0f} per {interval}"
        except (ValueError, TypeError):
            pass
    
    return ""

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'message': 'CareerSync API v4.0 - Enhanced ConvoFM Matching',
        'version': '4.0.0',
        'features': {
            'job_scraping': JOBSPY_AVAILABLE,
            'resume_parsing': True,
            'enhanced_convfm_matching': True,
            'role_validation': True,
            'semantic_analysis': bool(OPENAI_API_KEY),
            'fallback_prevention': True
        },
        'improvements': [
            'Role compatibility validation',
            'Enhanced ConvoFM-based matching',
            'Semantic job-resume analysis',
            'Weighted scoring with role relevance',
            'Prevention of incompatible role matches'
        ]
    })

@app.route('/classify-and-match', methods=['POST'])
def classify_and_match():
    """Enhanced classification and matching endpoint with improved accuracy"""
    try:
        # Validate resume file
        if 'resume' not in request.files:
            return jsonify({'success': False, 'error': 'No resume file provided'}), 400
        
        file = request.files['resume']
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'}), 400
        
        # Parse resume
        logger.info(f"Parsing resume: {file.filename}")
        resume_data = resume_parser.parse_resume(file)
        resume_text = resume_data.get('full_text', '')
        
        if not resume_text:
            return jsonify({'success': False, 'error': 'Could not extract text from resume'}), 400
        
        logger.info(f"Resume parsed successfully. Text length: {len(resume_text)} characters")
        
        # Get search parameters
        job_title = request.form.get('job_title', '').strip()
        location = request.form.get('location', 'India').strip()
        
        # Parse site names
        site_names = ['linkedin', 'indeed']
        try:
            scraping_params = request.form.get('job_scraping_params')
            if scraping_params:
                import json
                params = json.loads(scraping_params)
                site_names = params.get('site_name', site_names)
        except:
            pass
        
        # Validate site names
        valid_sites = ['linkedin', 'indeed', 'glassdoor']
        site_names = [s.lower() for s in site_names if s.lower() in valid_sites]
        if not site_names:
            site_names = ['linkedin', 'indeed']
        
        # Scrape jobs if JobSpy is available
        scraped_jobs = []
        if JOBSPY_AVAILABLE:
            try:
                results_wanted = 25  # Increased for better matching
                search_term = job_title if job_title else 'software developer'
                
                logger.info(f"Scraping {results_wanted} jobs for '{search_term}' in {location}")
                
                jobs_df = scrape_jobs(
                    site_name=site_names,
                    search_term=search_term,
                    location=location,
                    results_wanted=results_wanted,
                    hours_old=168,
                    country_indeed='India',
                    linkedin_fetch_description=True
                )
                
                if jobs_df is not None and not jobs_df.empty:
                    jobs_df = jobs_df.fillna('')
                    for i, row in jobs_df.iterrows():
                        scraped_jobs.append(process_scraped_job(row, i + 1, location))
                    
                    logger.info(f"Successfully scraped {len(scraped_jobs)} jobs")
                
            except Exception as e:
                logger.error(f"Job scraping error: {e}")
        
        # Process with improved matching engine
        logger.info("Processing with Enhanced ConvoFM Matching Engine...")
        result = improved_matching_engine.process_recommendation_request(
            resume_text=resume_text,
            job_title=job_title,
            scraped_jobs=scraped_jobs,
            location=location
        )
        
        # Add metadata
        if result.get('success'):
            result['scraping_info'] = {
                'sites_requested': site_names,
                'jobs_scraped': len(scraped_jobs),
                'scraping_available': JOBSPY_AVAILABLE
            }
            
            result['resume_parsing_details'] = {
                'filename': file.filename,
                'text_length': len(resume_text),
                'skills_extracted': len(resume_data.get('skills', [])),
                'experience_years': resume_data.get('experience_years', 0),
                'parsing_method': 'enhanced_parser'
            }
            
            result['api_info'] = {
                'version': '4.0.0',
                'matching_engine': 'enhanced_convfm',
                'features_used': {
                    'role_validation': True,
                    'semantic_analysis': bool(OPENAI_API_KEY),
                    'weighted_scoring': True,
                    'fallback_prevention': True
                }
            }
            
            # Log quality metrics
            quality_metrics = result.get('quality_metrics', {})
            logger.info(f"Matching completed - Avg Score: {quality_metrics.get('avg_match_score', 0):.1f}%, "
                       f"Compatible Jobs: {quality_metrics.get('role_compatible_jobs', 0)}, "
                       f"High Confidence: {quality_metrics.get('high_confidence_matches', 0)}")
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error in enhanced classify-and-match: {e}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e),
            'message': 'Failed to process request with enhanced matching engine',
            'api_version': '4.0.0'
        }), 500

@app.route('/validate-match', methods=['POST'])
def validate_match():
    """
    New endpoint to validate a specific job-resume match
    """
    try:
        data = request.get_json()
        
        if not data or 'resume_text' not in data or 'job_description' not in data:
            return jsonify({'success': False, 'error': 'Missing resume_text or job_description'}), 400
        
        resume_text = data['resume_text']
        job_description = data['job_description']
        job_title = data.get('job_title', 'Unknown Position')
        
        # Extract profiles
        resume_profile = improved_matching_engine.convfm_matcher.extract_resume_profile(resume_text)
        job_requirements = improved_matching_engine.convfm_matcher.extract_job_requirements(job_description, job_title)
        
        # Calculate match
        match_result = improved_matching_engine.convfm_matcher.calculate_enhanced_match(
            resume_profile, job_requirements, job_description
        )
        
        return jsonify({
            'success': True,
            'match_result': {
                'overall_score': round(match_result.overall_score * 100, 1),
                'role_compatibility': match_result.role_compatibility,
                'matching_skills': match_result.matching_skills,
                'missing_skills': match_result.missing_critical_skills,
                'recommendation_reason': match_result.recommendation_reason,
                'improvement_suggestions': match_result.improvement_suggestions,
                'score_breakdown': {
                    'role_relevance': round(match_result.role_relevance_score * 100, 1),
                    'skill_match': round(match_result.skill_match_score * 100, 1),
                    'experience_match': round(match_result.experience_match_score * 100, 1),
                    'domain_match': round(match_result.domain_match_score * 100, 1)
                }
            },
            'profiles_extracted': {
                'resume_profile': resume_profile,
                'job_requirements': job_requirements
            }
        })
        
    except Exception as e:
        logger.error(f"Error in validate-match: {e}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e),
            'message': 'Failed to validate match'
        }), 500

@app.route('/debug-matching', methods=['POST'])
def debug_matching():
    """
    Debug endpoint to understand matching decisions
    """
    try:
        data = request.get_json()
        
        if not data or 'resume_text' not in data:
            return jsonify({'success': False, 'error': 'Missing resume_text'}), 400
        
        resume_text = data['resume_text']
        
        # Extract resume profile with debug info
        resume_profile = improved_matching_engine.convfm_matcher.extract_resume_profile(resume_text)
        
        # Get role categories and their compatibility
        role_categories = list(improved_matching_engine.convfm_matcher.role_categories.keys())
        
        return jsonify({
            'success': True,
            'debug_info': {
                'extracted_profile': resume_profile,
                'available_role_categories': role_categories,
                'matching_thresholds': {
                    'min_match_threshold': improved_matching_engine.min_match_threshold,
                    'role_mismatch_threshold': improved_matching_engine.role_mismatch_threshold
                },
                'api_features': {
                    'convfm_enabled': bool(OPENAI_API_KEY),
                    'role_validation': True,
                    'semantic_analysis': True
                }
            }
        })
        
    except Exception as e:
        logger.error(f"Error in debug-matching: {e}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e),
            'message': 'Failed to debug matching'
        }), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found', 'api_version': '4.0.0'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error', 'api_version': '4.0.0'}), 500

if __name__ == '__main__':
    logger.info("="*70)
    logger.info("Starting CareerSync API v4.0 - Enhanced ConvoFM Matching")
    logger.info("="*70)
    logger.info(f"JobSpy Scraping: {'✓' if JOBSPY_AVAILABLE else '✗'}")
    logger.info(f"Resume Parser: ✓")
    logger.info(f"Enhanced ConvoFM Matching: ✓")
    logger.info(f"Role Validation: ✓")
    logger.info(f"Semantic Analysis: {'✓' if OPENAI_API_KEY else '✗ (Set OPENAI_API_KEY)'}")
    logger.info(f"Fallback Prevention: ✓")
    logger.info("="*70)
    logger.info("New Features:")
    logger.info("- Role compatibility validation prevents 100% wrong matches")
    logger.info("- ConvoFM-based semantic understanding of resumes and jobs")
    logger.info("- Weighted scoring with role relevance as primary factor")
    logger.info("- Enhanced job requirement extraction")
    logger.info("- Detailed match explanations and improvement suggestions")
    logger.info("="*70)
    logger.info("API Endpoints:")
    logger.info("- POST /classify-and-match (Enhanced)")
    logger.info("- POST /validate-match (New)")
    logger.info("- POST /debug-matching (New)")
    logger.info("- GET /health")
    logger.info("="*70)
    logger.info("API running on http://localhost:5000")
    logger.info("="*70)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
