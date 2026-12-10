import React, { useState } from 'react';
import { 
  User, 
  Briefcase, 
  Award, 
  TrendingUp, 
  Target, 
  Code, 
  Database, 
  Cloud, 
  Settings,
  ChevronDown,
  ChevronUp,
  Star,
  Building,
  Calendar
} from 'lucide-react';

const ProfileAnalysis = ({ analysis, userProfile }) => {
  const [expandedSections, setExpandedSections] = useState({
    skills: false,
    experience: false,
    projects: false,
    recommendations: false
  });

  const toggleSection = (section) => {
    setExpandedSections(prev => ({
      ...prev,
      [section]: !prev[section]
    }));
  };

  if (!analysis) return null;

  // Handle both legacy and new classification engine data
  const isClassificationEngine = analysis.classification_details || userProfile?.category;
  
  let basic_info, skills_analysis, experience_analysis, professional_profile, jobRecommendations, profileCategory;
  
  if (isClassificationEngine) {
    // NEW: Classification Engine data structure
    basic_info = {
      experience_years: userProfile?.experience_years || 0,
      education: { degree: analysis.resume_parsing?.education_level || 'Not specified' }
    };
    skills_analysis = {
      all_skills: userProfile?.skills || [],
      total_skills_count: userProfile?.skills?.length || 0,
      technical_skills: userProfile?.tech_stack || [],
      skill_categories: userProfile?.domains || []
    };
    profileCategory = {
      category: userProfile?.category || 'Other',
      confidence: 95, // High confidence for classification engine
      description: `Classified as ${userProfile?.category || 'Other'} based on resume analysis`
    };
    jobRecommendations = {
      primary_roles: [`${userProfile?.category}`, `Senior ${userProfile?.category}`, `Lead ${userProfile?.category}`],
      related_roles: userProfile?.tech_stack?.slice(0, 3) || [],
      growth_roles: [`Principal ${userProfile?.category}`, `${userProfile?.category} Manager`]
    };
  } else {
    // LEGACY: Enhanced analysis data structure
    const resumeAnalysis = analysis.resume_analysis || {};
    basic_info = resumeAnalysis.basic_info;
    skills_analysis = resumeAnalysis.skills_analysis;
    experience_analysis = resumeAnalysis.experience_analysis;
    professional_profile = resumeAnalysis.professional_profile;
    jobRecommendations = analysis.job_recommendations || {};
    profileCategory = professional_profile?.profile_category || {};
  }

  // Get category color based on confidence
  const getCategoryColor = (confidence) => {
    if (confidence >= 15) return 'bg-green-100 text-green-800 border-green-200';
    if (confidence >= 10) return 'bg-blue-100 text-blue-800 border-blue-200';
    if (confidence >= 5) return 'bg-yellow-100 text-yellow-800 border-yellow-200';
    return 'bg-gray-100 text-gray-800 border-gray-200';
  };

  const getExperienceLevel = (level) => {
    const levels = {
      'entry': { label: 'Entry Level', color: 'bg-green-100 text-green-800' },
      'junior': { label: 'Junior Level', color: 'bg-blue-100 text-blue-800' },
      'mid': { label: 'Mid Level', color: 'bg-purple-100 text-purple-800' },
      'senior': { label: 'Senior Level', color: 'bg-orange-100 text-orange-800' },
      'lead': { label: 'Lead Level', color: 'bg-red-100 text-red-800' }
    };
    return levels[level] || { label: level, color: 'bg-gray-100 text-gray-800' };
  };

  return (
    <div className="space-y-6">
      {/* Profile Category & Overview */}
      <div className="bg-white rounded-xl shadow-sm p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-semibold text-gray-900 flex items-center">
            <User className="h-5 w-5 mr-2" />
            Profile Analysis
          </h3>
          <div className="flex items-center space-x-2">
            <span className={`px-3 py-1 rounded-full text-sm font-medium border ${getCategoryColor(profileCategory.confidence_score)}`}>
              {profileCategory.primary_category || 'General Developer'}
            </span>
            <span className="text-xs text-gray-500">
              {profileCategory.confidence_score || 0}% confidence
            </span>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="text-center p-4 bg-gray-50 rounded-lg">
            <Calendar className="h-6 w-6 text-gray-600 mx-auto mb-2" />
            <div className="text-lg font-semibold text-gray-900">
              {basic_info?.experience_years || 0}
            </div>
            <div className="text-sm text-gray-600">Years Experience</div>
          </div>
          
          <div className="text-center p-4 bg-gray-50 rounded-lg">
            <Code className="h-6 w-6 text-gray-600 mx-auto mb-2" />
            <div className="text-lg font-semibold text-gray-900">
              {skills_analysis?.total_skills_count || 0}
            </div>
            <div className="text-sm text-gray-600">Skills Detected</div>
          </div>
          
          <div className="text-center p-4 bg-gray-50 rounded-lg">
            <Award className="h-6 w-6 text-gray-600 mx-auto mb-2" />
            <div className="text-lg font-semibold text-gray-900">
              {professional_profile?.certifications?.length || 0}
            </div>
            <div className="text-sm text-gray-600">Certifications</div>
          </div>
        </div>

        {/* Experience Level */}
        {jobRecommendations.experience_level && (
          <div className="mt-4 flex items-center justify-center">
            <span className={`px-4 py-2 rounded-full text-sm font-medium ${getExperienceLevel(jobRecommendations.experience_level).color}`}>
              {getExperienceLevel(jobRecommendations.experience_level).label}
            </span>
          </div>
        )}
      </div>

      {/* Tech Stack Analysis */}
      <div className="bg-white rounded-xl shadow-sm p-6">
        <button
          onClick={() => toggleSection('skills')}
          className="w-full flex items-center justify-between text-left"
        >
          <h3 className="text-lg font-semibold text-gray-900 flex items-center">
            <Code className="h-5 w-5 mr-2" />
            Technical Skills & Stack
          </h3>
          {expandedSections.skills ? <ChevronUp className="h-5 w-5" /> : <ChevronDown className="h-5 w-5" />}
        </button>

        {expandedSections.skills && (
          <div className="mt-4 space-y-4">
            {skills_analysis?.tech_stack && Object.entries(skills_analysis.tech_stack).map(([category, items]) => {
              if (!items || items.length === 0) return null;
              
              const iconMap = {
                programming_languages: <Code className="h-4 w-4" />,
                frameworks: <Settings className="h-4 w-4" />,
                databases: <Database className="h-4 w-4" />,
                cloud_platforms: <Cloud className="h-4 w-4" />,
                tools: <Settings className="h-4 w-4" />
              };

              return (
                <div key={category}>
                  <div className="flex items-center mb-2">
                    {iconMap[category]}
                    <span className="ml-2 text-sm font-medium text-gray-700 capitalize">
                      {category.replace('_', ' ')}
                    </span>
                  </div>
                  <div className="flex flex-wrap gap-2">
                    {items.map((item, index) => (
                      <span
                        key={index}
                        className="px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded-full"
                      >
                        {item}
                      </span>
                    ))}
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>

      {/* Work Experience */}
      {experience_analysis?.work_experience && experience_analysis.work_experience.length > 0 && (
        <div className="bg-white rounded-xl shadow-sm p-6">
          <button
            onClick={() => toggleSection('experience')}
            className="w-full flex items-center justify-between text-left"
          >
            <h3 className="text-lg font-semibold text-gray-900 flex items-center">
              <Briefcase className="h-5 w-5 mr-2" />
              Work Experience ({experience_analysis.total_work_entries})
            </h3>
            {expandedSections.experience ? <ChevronUp className="h-5 w-5" /> : <ChevronDown className="h-5 w-5" />}
          </button>

          {expandedSections.experience && (
            <div className="mt-4 space-y-4">
              {experience_analysis.work_experience.map((job, index) => (
                <div key={index} className="border-l-4 border-blue-200 pl-4 py-2">
                  <div className="flex items-start justify-between">
                    <div>
                      <h4 className="font-medium text-gray-900">{job.role || 'Role not specified'}</h4>
                      <div className="flex items-center text-sm text-gray-600 mt-1">
                        <Building className="h-4 w-4 mr-1" />
                        <span>{job.company || 'Company not specified'}</span>
                        {job.duration && (
                          <>
                            <span className="mx-2">•</span>
                            <Calendar className="h-4 w-4 mr-1" />
                            <span>{job.duration}</span>
                          </>
                        )}
                      </div>
                    </div>
                  </div>
                  {job.responsibilities && job.responsibilities.length > 0 && (
                    <ul className="mt-2 text-sm text-gray-600 space-y-1">
                      {job.responsibilities.slice(0, 3).map((resp, respIndex) => (
                        <li key={respIndex} className="flex items-start">
                          <span className="text-blue-500 mr-2">•</span>
                          <span>{resp}</span>
                        </li>
                      ))}
                    </ul>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Projects */}
      {experience_analysis?.projects && experience_analysis.projects.length > 0 && (
        <div className="bg-white rounded-xl shadow-sm p-6">
          <button
            onClick={() => toggleSection('projects')}
            className="w-full flex items-center justify-between text-left"
          >
            <h3 className="text-lg font-semibold text-gray-900 flex items-center">
              <Target className="h-5 w-5 mr-2" />
              Projects ({experience_analysis.total_projects})
            </h3>
            {expandedSections.projects ? <ChevronUp className="h-5 w-5" /> : <ChevronDown className="h-5 w-5" />}
          </button>

          {expandedSections.projects && (
            <div className="mt-4 space-y-4">
              {experience_analysis.projects.map((project, index) => (
                <div key={index} className="border rounded-lg p-4 bg-gray-50">
                  <h4 className="font-medium text-gray-900 mb-2">{project.name}</h4>
                  {project.description && (
                    <p className="text-sm text-gray-600 mb-3">{project.description}</p>
                  )}
                  {project.technologies && project.technologies.length > 0 && (
                    <div className="flex flex-wrap gap-1">
                      {project.technologies.map((tech, techIndex) => (
                        <span
                          key={techIndex}
                          className="px-2 py-1 bg-green-100 text-green-800 text-xs rounded-full"
                        >
                          {tech}
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Job Recommendations Summary */}
      <div className="bg-white rounded-xl shadow-sm p-6">
        <button
          onClick={() => toggleSection('recommendations')}
          className="w-full flex items-center justify-between text-left"
        >
          <h3 className="text-lg font-semibold text-gray-900 flex items-center">
            <TrendingUp className="h-5 w-5 mr-2" />
            Career Recommendations
          </h3>
          {expandedSections.recommendations ? <ChevronUp className="h-5 w-5" /> : <ChevronDown className="h-5 w-5" />}
        </button>

        {expandedSections.recommendations && (
          <div className="mt-4 space-y-4">
            {/* Match Strength */}
            <div className="bg-gradient-to-r from-blue-50 to-indigo-50 rounded-lg p-4">
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm font-medium text-gray-700">Match Strength</span>
                <span className="text-lg font-bold text-blue-600">
                  {jobRecommendations.recommendations_summary?.match_strength || 0}/100
                </span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div 
                  className="bg-blue-600 h-2 rounded-full transition-all duration-500"
                  style={{ width: `${jobRecommendations.recommendations_summary?.match_strength || 0}%` }}
                ></div>
              </div>
            </div>

            {/* Career Progression */}
            {jobRecommendations.career_progression && (
              <div className="space-y-3">
                <h4 className="font-medium text-gray-900">Career Progression Path</h4>
                
                {jobRecommendations.career_progression.current_level_roles && (
                  <div>
                    <span className="text-sm font-medium text-green-600">Current Level:</span>
                    <div className="mt-1 flex flex-wrap gap-1">
                      {jobRecommendations.career_progression.current_level_roles.slice(0, 3).map((role, index) => (
                        <span key={index} className="px-2 py-1 bg-green-100 text-green-800 text-xs rounded-full">
                          {role}
                        </span>
                      ))}
                    </div>
                  </div>
                )}

                {jobRecommendations.career_progression.next_level_roles && (
                  <div>
                    <span className="text-sm font-medium text-blue-600">Next Level:</span>
                    <div className="mt-1 flex flex-wrap gap-1">
                      {jobRecommendations.career_progression.next_level_roles.slice(0, 3).map((role, index) => (
                        <span key={index} className="px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded-full">
                          {role}
                        </span>
                      ))}
                    </div>
                  </div>
                )}

                {jobRecommendations.career_progression.long_term_goals && (
                  <div>
                    <span className="text-sm font-medium text-purple-600">Long-term Goals:</span>
                    <div className="mt-1 flex flex-wrap gap-1">
                      {jobRecommendations.career_progression.long_term_goals.slice(0, 3).map((role, index) => (
                        <span key={index} className="px-2 py-1 bg-purple-100 text-purple-800 text-xs rounded-full">
                          {role}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}

            {/* Domain Expertise */}
            {professional_profile?.domains && professional_profile.domains.length > 0 && (
              <div>
                <span className="text-sm font-medium text-gray-700">Domain Expertise:</span>
                <div className="mt-1 flex flex-wrap gap-1">
                  {professional_profile.domains.map((domain, index) => (
                    <span key={index} className="px-2 py-1 bg-orange-100 text-orange-800 text-xs rounded-full">
                      {domain}
                    </span>
                  ))}
                </div>
              </div>
            )}

            {/* Total Recommendations */}
            <div className="flex items-center justify-between pt-4 border-t">
              <span className="text-sm text-gray-600">Total Job Roles Recommended:</span>
              <span className="font-semibold text-gray-900">
                {jobRecommendations.recommendations_summary?.total_roles || 0}
              </span>
            </div>
          </div>
        )}
      </div>

      {/* Debug Information for Classification Engine */}
      {isClassificationEngine && analysis.debug_info && (
        <div className="bg-gray-50 rounded-xl shadow-sm p-6 border border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900 flex items-center mb-4">
            <Settings className="h-5 w-5 mr-2" />
            Classification Debug Info
          </h3>
          <div className="space-y-3 text-sm">
            <div className="grid grid-cols-2 gap-4">
              <div>
                <span className="font-medium text-gray-700">Sample Jobs Used:</span>
                <span className={`ml-2 px-2 py-1 rounded-full text-xs ${
                  analysis.sample_jobs_used 
                    ? 'bg-yellow-100 text-yellow-800' 
                    : 'bg-green-100 text-green-800'
                }`}>
                  {analysis.sample_jobs_used ? 'Yes (Demo Mode)' : 'No (Real Scraping)'}
                </span>
              </div>
              <div>
                <span className="font-medium text-gray-700">Keywords Matched:</span>
                <span className="ml-2 text-gray-900">
                  {analysis.debug_info.classification_keywords_matched?.keywords_matched || 0} / {analysis.debug_info.classification_keywords_matched?.keywords_checked || 0}
                </span>
              </div>
            </div>
            
            {analysis.matching_keywords && analysis.matching_keywords.length > 0 && (
              <div>
                <span className="font-medium text-gray-700">Matching Keywords:</span>
                <div className="mt-1 flex flex-wrap gap-1">
                  {analysis.matching_keywords.map((keyword, index) => (
                    <span key={index} className="px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded-full">
                      {keyword}
                    </span>
                  ))}
                </div>
              </div>
            )}
            
            {analysis.debug_info.classification_keywords_matched?.matched_keywords && (
              <div>
                <span className="font-medium text-gray-700">Resume Keywords Found:</span>
                <div className="mt-1 flex flex-wrap gap-1">
                  {analysis.debug_info.classification_keywords_matched.matched_keywords.map((keyword, index) => (
                    <span key={index} className="px-2 py-1 bg-green-100 text-green-800 text-xs rounded-full">
                      {keyword}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Certifications */}
      {professional_profile?.certifications && professional_profile.certifications.length > 0 && (
        <div className="bg-white rounded-xl shadow-sm p-6">
          <h3 className="text-lg font-semibold text-gray-900 flex items-center mb-4">
            <Award className="h-5 w-5 mr-2" />
            Certifications
          </h3>
          <div className="space-y-2">
            {professional_profile.certifications.map((cert, index) => (
              <div key={index} className="flex items-center">
                <Star className="h-4 w-4 text-yellow-500 mr-2" />
                <span className="text-sm text-gray-700">{cert}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default ProfileAnalysis;
