// Fixed CareerSync API Service
// Now properly handles role-validated matching scores

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000';

// Check API health
const checkApiHealth = async () => {
  try {
    const response = await fetch(`${API_BASE_URL}/health`, {
      method: 'GET',
      signal: AbortSignal.timeout(5000)
    });
    return response.ok;
  } catch (error) {
    console.error('API health check failed:', error.message);
    return false;
  }
};

// Main processing function
export const processResumeWithClassification = async (formData) => {
  try {
    // Check API availability
    const apiAvailable = await checkApiHealth();
    
    if (!apiAvailable) {
      throw new Error('Backend API is not available. Please try again later.');
    }
    
    // Extract form parameters
    const jobTitle = formData.get('job_title') || '';
    const location = formData.get('location') || 'India';
    const resultsWanted = parseInt(formData.get('results_wanted') || '20');
    
    // Parse site names
    let siteNames = ['linkedin', 'indeed'];
    try {
      const siteNameData = formData.get('site_name');
      if (siteNameData) {
        siteNames = JSON.parse(siteNameData);
      }
    } catch (e) {
      console.error('Failed to parse site_name:', e);
    }
    
    // Validate site names
    const validSites = ['linkedin', 'indeed', 'glassdoor'];
    siteNames = siteNames.filter(site => validSites.includes(site.toLowerCase()));
    if (siteNames.length === 0) {
      siteNames = ['linkedin', 'indeed'];
    }
    
    // Add scraping params
    formData.append('job_scraping_params', JSON.stringify({
      site_name: siteNames,
      search_term: jobTitle || 'software developer',
      location: location,
      results_wanted: resultsWanted
    }));
    
    // Call API
    const response = await fetch(`${API_BASE_URL}/classify-and-match`, {
      method: 'POST',
      body: formData
    });
    
    if (!response.ok) {
      throw new Error(`API request failed: ${response.status}`);
    }
    
    const result = await response.json();
    
    if (!result.success) {
      throw new Error(result.error || 'Classification failed');
    }
    
    // Transform response to standardized format
    return transformApiResponse(result, location, siteNames);
    
  } catch (error) {
    console.error('Processing error:', error);
    throw error;
  }
};

// Transform API response to consistent format
const transformApiResponse = (result, location, siteNames) => {
  return {
    user_profile: {
      category: result.candidate_profile.category,
      skills: result.candidate_profile.skills || [],
      experience_years: result.candidate_profile.experience_years || 0,
      tech_stack: result.candidate_profile.tech_stack || [],
      domains: result.candidate_profile.domains || [],
      role_confidence: result.candidate_profile.role_confidence || 0
    },
    recommendations: result.matched_jobs.map((job, index) => {
      // Use the ACTUAL match percentage from backend (with role validation)
      const matchPercentage = job.match_percentage || 0;
      const matchScore = matchPercentage / 100;
      
      // Get role validation info
      const validationInfo = job.validation_info || {};
      const roleCompatibility = job.role_compatibility || 0;
      const isRoleCompatible = validationInfo.roles_compatible || roleCompatibility >= 50;
      
      return {
        job: {
          id: job.id || index + 1,
          title: job.title || 'Unknown Position',
          company: job.company || 'Unknown Company',
          location: job.location || location,
          description: job.description || 'No description available',
          job_url: job.job_url || '#',
          site: job.site || 'unknown',
          salary: job.salary || '',
          job_type: job.job_type || 'Full-time',
          experience: job.experience || '',
          date_posted: job.date_posted || 'Recent'
        },
        match_score: matchScore,
        match_percentage: Math.round(matchPercentage),
        match_reason: job.match_reason || 'role_validated_match',
        // Skill arrays from backend
        matching_skills: job.matched_keywords || [],
        missing_skills: job.missing_keywords || [],
        // Role validation info
        role_validation: {
          candidate_role: validationInfo.candidate_role || result.candidate_profile.category,
          job_role: validationInfo.job_role || 'Unknown',
          is_compatible: isRoleCompatible,
          compatibility_score: roleCompatibility
        },
        match_analysis: {
          match_percentages: {
            required_skills: job.score_breakdown?.skill_match || matchPercentage,
            overall_skills: matchPercentage,
            content_similarity: job.score_breakdown?.title_relevance || 70,
            experience_match: job.score_breakdown?.experience_match || 75,
            role_compatibility: roleCompatibility
          },
          matching_skills: {
            required_technical: job.matched_keywords || [],
            required_soft: []
          },
          missing_skills: {
            required_technical: job.missing_keywords || [],
            required_soft: []
          },
          overall_assessment: generateAssessment(matchPercentage, isRoleCompatible, roleCompatibility)
        },
        score_breakdown: {
          role_compatibility: roleCompatibility / 100,
          skill_match: (job.score_breakdown?.skill_match || 0) / 100,
          experience_match: (job.score_breakdown?.experience_match || 0) / 100,
          title_relevance: (job.score_breakdown?.title_relevance || 0) / 100,
          overall: matchScore
        },
        // Debug info for transparency
        debug_info: {
          raw_score: matchPercentage,
          role_compatible: isRoleCompatible,
          candidate_role: validationInfo.candidate_role,
          job_role: validationInfo.job_role,
          skill_match_data: job.skill_match_data
        }
      };
    }),
    total_jobs: result.total_jobs_found || 0,
    processing_info: {
      model_type: 'Role-Validated Matching Engine',
      processing_time: 'Real-time',
      candidate_category: result.candidate_profile.category,
      matching_strategy: result.matching_strategy?.primary_filter || 'role_validated',
      jobs_scraped: result.total_jobs_scraped || 0,
      role_validation_enabled: true,
      sites_used: siteNames,
      api_status: 'Connected',
      api_version: result.api_info?.version || '5.0.0',
      prevents_false_positives: true
    },
    quality_metrics: result.quality_metrics || {
      avg_match_score: 0,
      high_confidence_matches: 0,
      role_compatible_jobs: 0,
      total_matches: 0
    },
    search_criteria: {
      job_title: result.matching_strategy?.job_title_used || 'Role-based',
      location: location,
      category_used: result.matching_strategy?.category_used || result.candidate_profile.category,
      sites_requested: siteNames,
      role_validation: 'enabled'
    }
  };
};

// Generate assessment text based on role compatibility
const generateAssessment = (score, isRoleCompatible, roleCompatibility) => {
  if (!isRoleCompatible) {
    return `Limited role compatibility (${Math.round(roleCompatibility)}%) - Consider upskilling for this role`;
  }
  
  if (score >= 80) {
    return `Excellent match - Highly qualified for this position (${Math.round(roleCompatibility)}% role fit)`;
  }
  if (score >= 60) {
    return `Good match - Strong candidate with minor gaps (${Math.round(roleCompatibility)}% role fit)`;
  }
  if (score >= 40) {
    return `Moderate match - Some qualifications but significant gaps (${Math.round(roleCompatibility)}% role fit)`;
  }
  return `Limited match - Consider building more relevant skills (${Math.round(roleCompatibility)}% role fit)`;
};

// Legacy export for backward compatibility
export const processResume = processResumeWithClassification;