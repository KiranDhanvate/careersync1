import React, { useState } from 'react';
import { 
  Briefcase, 
  MapPin, 
  Building2, 
  ExternalLink, 
  TrendingUp, 
  CheckCircle, 
  AlertTriangle,
  Star,
  DollarSign,
  Clock,
  ChevronDown,
  ChevronUp,
  Target,
  BookOpen,
  Lightbulb,
  AlertCircle
} from 'lucide-react';

const EnhancedJobCard = ({ match, index, onApplyClick }) => {
  const [isExpanded, setIsExpanded] = useState(false);
  
  const job = match.job;
  const analysis = match.match_analysis;
  const suggestions = match.improvement_suggestions;
  const jobDetails = match.job_details;
  
  const getMatchScoreColor = (score) => {
    if (score >= 80) return 'text-green-600 bg-green-100 border-green-200';
    if (score >= 60) return 'text-yellow-600 bg-yellow-100 border-yellow-200';
    return 'text-orange-600 bg-orange-100 border-orange-200';
  };

  const getPriorityColor = (action) => {
    if (action.includes('🔴') || action.includes('HIGH')) return 'bg-red-50 border-red-200 text-red-800';
    if (action.includes('🟡') || action.includes('MEDIUM')) return 'bg-yellow-50 border-yellow-200 text-yellow-800';
    if (action.includes('🟢') || action.includes('READY')) return 'bg-green-50 border-green-200 text-green-800';
    return 'bg-blue-50 border-blue-200 text-blue-800';
  };

  // Handle both legacy and new classification engine data
  const isClassificationEngine = match.debug_info?.is_sample_job !== undefined;
  
  let requiredMatch, overallMatch, contentSim, expMatch;
  
  if (isClassificationEngine) {
    // NEW: Classification Engine scoring
    requiredMatch = match.match_percentage || 0;
    overallMatch = match.match_percentage || 0;
    contentSim = match.score_breakdown?.relevance || 0;
    expMatch = match.score_breakdown?.category_match || 0;
  } else {
    // LEGACY: Enhanced analysis scoring
    requiredMatch = analysis?.match_percentages?.required_skills || 0;
    overallMatch = analysis?.match_percentages?.overall_skills || 0;
    contentSim = analysis?.match_percentages?.content_similarity || 0;
    expMatch = analysis?.match_percentages?.experience_match || 0;
  }

  return (
    <div className="bg-white rounded-xl shadow-sm border hover:shadow-md transition-all duration-200">
      {/* Header */}
      <div className="p-6">
        <div className="flex items-start justify-between mb-4">
          <div className="flex-1">
            <div className="flex items-center gap-2 mb-2">
              <h3 className="text-lg font-semibold text-gray-900">{job.title}</h3>
              {jobDetails?.seniority_level && (
                <span className="px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded-full">
                  {jobDetails.seniority_level}
                </span>
              )}
              {jobDetails?.employment_type && (
                <span className="px-2 py-1 bg-purple-100 text-purple-800 text-xs rounded-full">
                  {jobDetails.employment_type}
                </span>
              )}
            </div>
            
            <div className="flex items-center flex-wrap gap-4 text-sm text-gray-600">
              <div className="flex items-center space-x-1">
                <Building2 className="h-4 w-4" />
                <span>{job.company}</span>
              </div>
              <div className="flex items-center space-x-1">
                <MapPin className="h-4 w-4" />
                <span>{job.location}</span>
              </div>
              {job.salary && (
                <div className="flex items-center space-x-1">
                  <DollarSign className="h-4 w-4" />
                  <span className="font-medium text-green-600">{job.salary}</span>
                </div>
              )}
              {job.date_posted && (
                <div className="flex items-center space-x-1">
                  <Clock className="h-4 w-4" />
                  <span>{job.date_posted}</span>
                </div>
              )}
            </div>
          </div>
          
          {/* Overall Match Score */}
          <div className={`flex items-center space-x-2 px-4 py-2 rounded-lg border ${getMatchScoreColor(overallMatch)}`}>
            <Star className="h-4 w-4" />
            <span className="font-semibold">{overallMatch.toFixed(1)}% Match</span>
          </div>
        </div>


        {/* Top Priority Action */}
        {suggestions?.priority_actions && suggestions.priority_actions.length > 0 && (
          <div className={`p-3 rounded-lg border mb-4 ${getPriorityColor(suggestions.priority_actions[0])}`}>
            <div className="flex items-center gap-2">
              <Target className="h-4 w-4" />
              <span className="font-medium text-sm">{suggestions.priority_actions[0]}</span>
            </div>
          </div>
        )}


        {/* Expand/Collapse Button */}
        <button
          onClick={() => setIsExpanded(!isExpanded)}
          className="w-full flex items-center justify-center gap-2 py-2 text-sm text-gray-600 hover:text-gray-800 border-t border-gray-100"
        >
          {isExpanded ? (
            <>
              <span>Hide Details</span>
              <ChevronUp className="h-4 w-4" />
            </>
          ) : (
            <>
              <span>Show Detailed Analysis</span>
              <ChevronDown className="h-4 w-4" />
            </>
          )}
        </button>
      </div>

      {/* Expanded Details */}
      {isExpanded && (
        <div className="border-t bg-gray-50 p-6 space-y-6">
          {/* Job Description */}
          <div>
            <h4 className="font-medium text-gray-900 mb-2">Job Description</h4>
            <p className="text-sm text-gray-700 whitespace-pre-line">{job.description}</p>
          </div>

          {/* Classification Engine Debug Info */}
          {isClassificationEngine && match.debug_info && (
            <div className="bg-blue-50 rounded-lg p-4 border border-blue-200">
              <h4 className="font-medium text-blue-900 mb-3 flex items-center">
                <Target className="h-4 w-4 mr-1" />
                Classification Engine Match Details
              </h4>
              
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                <div>
                  <span className="font-medium text-blue-700">Match Type:</span>
                  <span className={`ml-2 px-2 py-1 rounded-full text-xs ${
                    match.debug_info.is_sample_job 
                      ? 'bg-yellow-100 text-yellow-800' 
                      : 'bg-green-100 text-green-800'
                  }`}>
                    {match.debug_info.is_sample_job ? 'Demo Job' : 'Real Job'}
                  </span>
                </div>
                
                <div>
                  <span className="font-medium text-blue-700">Raw Score:</span>
                  <span className="ml-2 text-blue-900">{match.debug_info.raw_relevance_score || 0}</span>
                </div>
              </div>
              
              {match.debug_info.matched_keywords && match.debug_info.matched_keywords.length > 0 && (
                <div className="mt-3">
                  <span className="font-medium text-blue-700 block mb-2">Matched Keywords:</span>
                  <div className="flex flex-wrap gap-1">
                    {match.debug_info.matched_keywords.map((keyword, idx) => (
                      <span key={idx} className="px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded-full">
                        {keyword}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}


          {/* Improvement Suggestions */}
          {suggestions && suggestions.priority_actions && (
            <div>
              <h4 className="font-medium text-gray-900 mb-3 flex items-center">
                <Lightbulb className="h-4 w-4 mr-1" />
                Improvement Suggestions
              </h4>
              
              <div className="space-y-4">
                {/* Priority Actions */}
                {suggestions.priority_actions && suggestions.priority_actions.length > 0 && (
                  <div>
                    <h5 className="text-sm font-medium text-gray-800 mb-2">Priority Actions</h5>
                    <div className="space-y-2">
                      {suggestions.priority_actions.slice(0, 3).map((action, idx) => (
                        <div key={idx} className={`p-2 rounded border text-sm ${getPriorityColor(action)}`}>
                          {action}
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Skills to Add */}
                {suggestions.skills_to_add && suggestions.skills_to_add.length > 0 && (
                  <div>
                    <h5 className="text-sm font-medium text-gray-800 mb-2">Skills to Learn</h5>
                    <ul className="space-y-1">
                      {suggestions.skills_to_add.slice(0, 5).map((skill, idx) => (
                        <li key={idx} className="text-sm text-gray-700 flex items-center">
                          <BookOpen className="h-3 w-3 mr-2 text-orange-500" />
                          {skill}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                {/* Resume Improvements */}
                {suggestions.resume_improvements && suggestions.resume_improvements.length > 0 && (
                  <div>
                    <h5 className="text-sm font-medium text-gray-800 mb-2">Resume Improvements</h5>
                    <ul className="space-y-1">
                      {suggestions.resume_improvements.slice(0, 3).map((improvement, idx) => (
                        <li key={idx} className="text-sm text-gray-700 flex items-start">
                          <AlertCircle className="h-3 w-3 mr-2 mt-0.5 text-blue-500 flex-shrink-0" />
                          {improvement}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            </div>
          )}

          {/* Classification Engine Job Info */}
          {isClassificationEngine && (!suggestions || !suggestions.priority_actions) && (
            <div>
              <h4 className="font-medium text-gray-900 mb-3 flex items-center">
                <Target className="h-4 w-4 mr-1" />
                Job Match Information
              </h4>
              
              <div className="space-y-3 text-sm">
                <div className="p-3 bg-gray-50 rounded-lg">
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <span className="font-medium text-gray-700">Match Score:</span>
                      <span className="ml-2 text-gray-900">{match.match_percentage}%</span>
                    </div>
                    <div>
                      <span className="font-medium text-gray-700">Match Type:</span>
                      <span className="ml-2 text-gray-900">
                        {match.match_reason === 'sample_category_match' ? 'Demo' : 'Real'}
                      </span>
                    </div>
                  </div>
                  
                  {match.matching_skills && match.matching_skills.length > 0 && (
                    <div className="mt-3">
                      <span className="font-medium text-gray-700 block mb-2">Your Matching Skills:</span>
                      <div className="flex flex-wrap gap-1">
                        {match.matching_skills.slice(0, 6).map((skill, idx) => (
                          <span key={idx} className="px-2 py-1 bg-green-100 text-green-800 text-xs rounded-full">
                            {skill}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              </div>
            </div>
          )}

          {/* Job Requirements */}
          {jobDetails && (
            <div>
              <h4 className="font-medium text-gray-900 mb-3">Job Requirements</h4>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                {jobDetails.experience_requirements && (
                  <div>
                    <span className="font-medium text-gray-700">Experience:</span>
                    <span className="ml-2 text-gray-600">
                      {jobDetails.experience_requirements.description || 'Not specified'}
                    </span>
                  </div>
                )}
                {jobDetails.education_requirements && (
                  <div>
                    <span className="font-medium text-gray-700">Education:</span>
                    <span className="ml-2 text-gray-600">
                      {Array.isArray(jobDetails.education_requirements) 
                        ? jobDetails.education_requirements.join(', ')
                        : jobDetails.education_requirements || 'Not specified'}
                    </span>
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Footer */}
      <div className="px-6 py-4 border-t bg-white rounded-b-xl">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <span className="text-xs text-gray-500">Source:</span>
            <span className={`text-xs px-2 py-1 rounded-full font-medium ${
              job.site === 'linkedin' ? 'bg-blue-100 text-blue-800' :
              job.site === 'indeed' ? 'bg-green-100 text-green-800' :
              job.site === 'glassdoor' ? 'bg-teal-100 text-teal-800' :
              'bg-gray-100 text-gray-800'
            }`}>
              {job.site?.charAt(0).toUpperCase() + job.site?.slice(1) || 'Job Board'}
            </span>
          </div>
          <button
            onClick={() => onApplyClick(job.job_url, job.title, job.company, job.site)}
            className="inline-flex items-center space-x-1 px-4 py-2 bg-blue-600 text-white text-sm font-medium rounded-md hover:bg-blue-700 transition-colors"
          >
            <span>Apply Now</span>
            <ExternalLink className="h-4 w-4" />
          </button>
        </div>
      </div>
    </div>
  );
};

export default EnhancedJobCard;
