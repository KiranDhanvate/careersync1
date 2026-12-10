import React, { useState } from 'react';
import { 
  Briefcase, MapPin, Building2, ExternalLink, TrendingUp, CheckCircle, 
  AlertTriangle, Star, DollarSign, Clock, ChevronDown, ChevronUp, 
  Target, Lightbulb, XCircle, Shield, AlertCircle
} from 'lucide-react';

const EnhancedJobCard = ({ match, index, onApplyClick }) => {
  const [isExpanded, setIsExpanded] = useState(false);
  
  const job = match.job;
  const analysis = match.match_analysis || {};
  const matchPercentages = analysis.match_percentages || {};
  const roleValidation = match.role_validation || {};
  
  // Extract skills with fallbacks
  const matchingSkillsData = analysis.matching_skills || {};
  const missingSkillsData = analysis.missing_skills || {};
  
  const matchingTechnical = matchingSkillsData.required_technical || match.matching_skills || [];
  const missingTechnical = missingSkillsData.required_technical || match.missing_skills || [];
  
  // Calculate percentages
  const overallMatch = match.match_percentage || 0;
  const roleCompatibility = roleValidation.compatibility_score || matchPercentages.role_compatibility || 0;
  const skillMatch = matchPercentages.required_skills || overallMatch;
  const expMatch = matchPercentages.experience_match || 75;
  
  // Role compatibility status
  const isRoleCompatible = roleValidation.is_compatible !== false;
  const candidateRole = roleValidation.candidate_role || 'Your Role';
  const jobRole = roleValidation.job_role || 'Job Role';
  
  const getMatchScoreColor = (score) => {
    if (score >= 80) return 'text-green-600 bg-green-100 border-green-200';
    if (score >= 60) return 'text-yellow-600 bg-yellow-100 border-yellow-200';
    return 'text-orange-600 bg-orange-100 border-orange-200';
  };
  
  const getRoleCompatibilityColor = (score, isCompatible) => {
    if (!isCompatible || score < 50) return 'text-red-600 bg-red-100 border-red-200';
    if (score >= 80) return 'text-green-600 bg-green-100 border-green-200';
    if (score >= 60) return 'text-yellow-600 bg-yellow-100 border-yellow-200';
    return 'text-orange-600 bg-orange-100 border-orange-200';
  };

  return (
    <div className="bg-white rounded-xl shadow-sm border hover:shadow-md transition-all duration-200">
      {/* Header */}
      <div className="p-6">
        <div className="flex items-start justify-between mb-4">
          <div className="flex-1">
            <div className="flex items-center gap-2 mb-2">
              <h3 className="text-lg font-semibold text-gray-900">{job.title}</h3>
              <span className="px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded-full">
                {job.job_type || 'Full-time'}
              </span>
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
          
          {/* Match Score Badge */}
          <div className={`flex items-center space-x-2 px-4 py-2 rounded-lg border ${getMatchScoreColor(overallMatch)}`}>
            <Star className="h-4 w-4" />
            <span className="font-semibold">{overallMatch}% Match</span>
          </div>
        </div>

        {/* Role Compatibility Badge */}
        <div className={`p-3 rounded-lg border mb-4 ${getRoleCompatibilityColor(roleCompatibility, isRoleCompatible)}`}>
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Shield className="h-4 w-4" />
              <span className="text-sm font-medium">
                Role Compatibility: {Math.round(roleCompatibility)}%
              </span>
            </div>
            {!isRoleCompatible && (
              <AlertCircle className="h-4 w-4" />
            )}
          </div>
          <div className="text-xs mt-1">
            Your Role: <strong>{candidateRole}</strong> → Job Role: <strong>{jobRole}</strong>
          </div>
          {!isRoleCompatible && (
            <div className="text-xs mt-1 font-medium">
              ⚠️ Low role compatibility - significant upskilling may be required
            </div>
          )}
        </div>

        {/* Quick Match Overview */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-4">
          <div className="text-center p-2 bg-gray-50 rounded-lg">
            <div className={`text-lg font-bold ${isRoleCompatible ? 'text-green-600' : 'text-red-600'}`}>
              {Math.round(roleCompatibility)}%
            </div>
            <div className="text-xs text-gray-600">Role Fit</div>
          </div>
          <div className="text-center p-2 bg-gray-50 rounded-lg">
            <div className="text-lg font-bold text-blue-600">{Math.round(skillMatch)}%</div>
            <div className="text-xs text-gray-600">Skills Match</div>
          </div>
          <div className="text-center p-2 bg-gray-50 rounded-lg">
            <div className="text-lg font-bold text-purple-600">{overallMatch}%</div>
            <div className="text-xs text-gray-600">Overall</div>
          </div>
          <div className="text-center p-2 bg-gray-50 rounded-lg">
            <div className="text-lg font-bold text-orange-600">{Math.round(expMatch)}%</div>
            <div className="text-xs text-gray-600">Experience</div>
          </div>
        </div>

        {/* Skills Display */}
        <div className="space-y-3 mb-4">
          {/* Matching Skills */}
          {matchingTechnical.length > 0 && (
            <div className="p-3 bg-green-50 rounded-lg border border-green-200">
              <h4 className="text-sm font-medium text-green-900 mb-2 flex items-center">
                <CheckCircle className="h-4 w-4 text-green-600 mr-2" />
                Your Matching Skills ({matchingTechnical.length})
              </h4>
              <div className="flex flex-wrap gap-1">
                {matchingTechnical.map((skill, idx) => (
                  <span key={idx} className="px-2 py-1 bg-green-100 text-green-800 text-xs rounded-full font-medium">
                    ✓ {skill}
                  </span>
                ))}
              </div>
            </div>
          )}

          {/* Missing Skills */}
          {missingTechnical.length > 0 && (
            <div className="p-3 bg-orange-50 rounded-lg border border-orange-200">
              <h4 className="text-sm font-medium text-orange-900 mb-2 flex items-center">
                <XCircle className="h-4 w-4 text-orange-600 mr-2" />
                Skills Gap ({missingTechnical.length})
              </h4>
              <div className="flex flex-wrap gap-1">
                {missingTechnical.slice(0, 8).map((skill, idx) => (
                  <span key={idx} className="px-2 py-1 bg-orange-100 text-orange-800 text-xs rounded-full font-medium">
                    ✗ {skill}
                  </span>
                ))}
              </div>
              {!isRoleCompatible && (
                <p className="text-xs text-orange-700 mt-2">
                  ⚠️ Role mismatch - these skills are critical for this position
                </p>
              )}
            </div>
          )}

          {/* No missing skills message */}
          {missingTechnical.length === 0 && matchingTechnical.length > 0 && (
            <div className="p-3 bg-blue-50 rounded-lg border border-blue-200">
              <p className="text-sm text-blue-800">
                🎉 Great! You have all the key technical skills for this role.
              </p>
            </div>
          )}
        </div>

        {/* Assessment */}
        {analysis.overall_assessment && (
          <div className={`p-3 border rounded-lg mb-4 ${
            isRoleCompatible ? 'bg-blue-50 border-blue-200' : 'bg-yellow-50 border-yellow-200'
          }`}>
            <p className={`text-sm font-medium ${
              isRoleCompatible ? 'text-blue-800' : 'text-yellow-800'
            }`}>
              📊 {analysis.overall_assessment}
            </p>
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
              <span>Show Full Analysis & Job Description</span>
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
            <h4 className="font-medium text-gray-900 mb-2 flex items-center">
              <Briefcase className="h-4 w-4 mr-2" />
              Job Description
            </h4>
            <p className="text-sm text-gray-700 whitespace-pre-line">{job.description}</p>
          </div>

          {/* Detailed Match Breakdown */}
          <div>
            <h4 className="font-medium text-gray-900 mb-3 flex items-center">
              <TrendingUp className="h-4 w-4 mr-2" />
              Detailed Match Breakdown
            </h4>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {/* Role Compatibility */}
              <div className="space-y-2">
                <div className="flex justify-between text-sm">
                  <span className="font-medium">Role Compatibility</span>
                  <span className={`font-semibold ${isRoleCompatible ? 'text-green-600' : 'text-red-600'}`}>
                    {Math.round(roleCompatibility)}%
                  </span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div 
                    className={`h-2 rounded-full transition-all ${isRoleCompatible ? 'bg-green-600' : 'bg-red-600'}`}
                    style={{ width: `${roleCompatibility}%` }}
                  />
                </div>
              </div>

              {/* Skills Match */}
              <div className="space-y-2">
                <div className="flex justify-between text-sm">
                  <span className="font-medium">Skills Match</span>
                  <span className="text-blue-600 font-semibold">{Math.round(skillMatch)}%</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div 
                    className="bg-blue-600 h-2 rounded-full transition-all" 
                    style={{ width: `${skillMatch}%` }}
                  />
                </div>
              </div>
              
              {/* Experience Match */}
              <div className="space-y-2">
                <div className="flex justify-between text-sm">
                  <span className="font-medium">Experience Level</span>
                  <span className="text-orange-600 font-semibold">{Math.round(expMatch)}%</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div 
                    className="bg-orange-600 h-2 rounded-full transition-all" 
                    style={{ width: `${expMatch}%` }}
                  />
                </div>
              </div>

              {/* Overall Score */}
              <div className="space-y-2">
                <div className="flex justify-between text-sm">
                  <span className="font-medium">Overall Match</span>
                  <span className="text-purple-600 font-semibold">{overallMatch}%</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div 
                    className="bg-purple-600 h-2 rounded-full transition-all" 
                    style={{ width: `${overallMatch}%` }}
                  />
                </div>
              </div>
            </div>
          </div>

          {/* Improvement Suggestions */}
          {missingTechnical.length > 0 && (
            <div>
              <h4 className="font-medium text-gray-900 mb-3 flex items-center">
                <Lightbulb className="h-4 w-4 mr-2 text-yellow-500" />
                How to Improve Your Match
              </h4>
              
              <div className="space-y-2">
                <div className="p-3 bg-yellow-50 border border-yellow-200 rounded-lg">
                  <p className="text-sm font-medium text-yellow-900 mb-2">
                    Priority Skills to Learn:
                  </p>
                  <ul className="text-sm text-yellow-800 space-y-1">
                    {missingTechnical.slice(0, 5).map((skill, idx) => (
                      <li key={idx} className="flex items-start">
                        <Target className="h-3 w-3 mr-2 mt-0.5 flex-shrink-0" />
                        <span><strong>{skill}</strong> - {
                          !isRoleCompatible 
                            ? 'Critical for this role type' 
                            : 'Strengthen your application'
                        }</span>
                      </li>
                    ))}
                  </ul>
                </div>
                
                {!isRoleCompatible && (
                  <div className="p-3 bg-red-50 border border-red-200 rounded-lg">
                    <p className="text-sm text-red-800">
                      ⚠️ <strong>Role Mismatch:</strong> Your background ({candidateRole}) differs significantly from this role ({jobRole}). Consider if you're willing to transition roles or build foundational skills first.
                    </p>
                  </div>
                )}
                
                <div className="p-3 bg-blue-50 border border-blue-200 rounded-lg">
                  <p className="text-sm text-blue-800">
                    💡 <strong>Tip:</strong> {
                      isRoleCompatible 
                        ? `Add projects demonstrating these skills to boost your score to 85%+`
                        : `Consider roles better aligned with your ${candidateRole} background for higher success rates`
                    }
                  </p>
                </div>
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