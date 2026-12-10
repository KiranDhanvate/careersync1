import React, { useState } from 'react';
import ResumeUpload from './components/ResumeUpload';
import JobRecommendations from './components/JobRecommendations';
import ProfileAnalysis from './components/ProfileAnalysis';
import { Briefcase, Target, Zap, Brain, TrendingUp } from 'lucide-react';

function App() {
  const [recommendations, setRecommendations] = useState(null);
  const [loading, setLoading] = useState(false);
  const [userProfile, setUserProfile] = useState(null);
  const [enhancedAnalysis, setEnhancedAnalysis] = useState(null);
  const [analysisMode, setAnalysisMode] = useState('enhanced'); // 'enhanced' or 'basic'

  const handleRecommendationsReceived = (data) => {
    setRecommendations(data.recommendations);
    setUserProfile(data.user_profile);
    setEnhancedAnalysis(data.enhanced_analysis);
    setLoading(false);
  };

  const handleLoadingStart = () => {
    setLoading(true);
    setRecommendations(null);
    setEnhancedAnalysis(null);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className="bg-primary-500 p-2 rounded-lg">
                <Briefcase className="h-6 w-6 text-white" />
              </div>
              <div>
                <h1 className="text-2xl font-bold text-gray-900">CareerSync</h1>
                <p className="text-sm text-gray-600">Smart Classification & Job Title Priority Matching</p>
              </div>
            </div>
            <div className="flex items-center space-x-6 text-sm text-gray-600">
              <div className="flex items-center space-x-1">
                <Brain className="h-4 w-4" />
                <span>Profile Analysis</span>
              </div>
              <div className="flex items-center space-x-1">
                <Target className="h-4 w-4" />
                <span>Smart Matching</span>
              </div>
              <div className="flex items-center space-x-1">
                <Zap className="h-4 w-4" />
                <span>Job Title Priority</span>
              </div>
              <div className="flex items-center space-x-1">
                <TrendingUp className="h-4 w-4" />
                <span>Career Growth</span>
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Upload Section */}
          <div className="space-y-6">
            <div className="bg-white rounded-xl shadow-sm p-6">
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-xl font-semibold text-gray-900">
                  Upload Your Resume
                </h2>
                <div className="flex items-center space-x-2">
                  <button
                    onClick={() => setAnalysisMode('enhanced')}
                    className={`px-3 py-1 text-xs rounded-full transition-colors ${
                      analysisMode === 'enhanced'
                        ? 'bg-blue-100 text-blue-800'
                        : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                    }`}
                  >
                    Enhanced
                  </button>
                  <button
                    onClick={() => setAnalysisMode('basic')}
                    className={`px-3 py-1 text-xs rounded-full transition-colors ${
                      analysisMode === 'basic'
                        ? 'bg-blue-100 text-blue-800'
                        : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                    }`}
                  >
                    Basic
                  </button>
                </div>
              </div>
              <p className="text-gray-600 mb-6">
                {analysisMode === 'enhanced' 
                  ? 'Get comprehensive profile analysis, categorization, and personalized job recommendations.'
                  : 'Quick resume parsing and job matching with our AI system.'
                }
              </p>
              <ResumeUpload 
                onRecommendationsReceived={handleRecommendationsReceived}
                onLoadingStart={handleLoadingStart}
                analysisMode={analysisMode}
              />
            </div>

            {/* Enhanced Profile Analysis */}
            {enhancedAnalysis && (
              <ProfileAnalysis 
                analysis={enhancedAnalysis}
                userProfile={userProfile}
              />
            )}
            
            {/* Basic User Profile Display */}
            {userProfile && !enhancedAnalysis && (
              <div className="bg-white rounded-xl shadow-sm p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Your Profile</h3>
                <div className="space-y-3">
                  {userProfile.category && (
                    <div>
                      <span className="text-sm font-medium text-gray-500">Profile Category:</span>
                      <span className="ml-2 px-3 py-1 bg-green-100 text-green-800 text-sm rounded-full font-medium">
                        {userProfile.category}
                      </span>
                    </div>
                  )}
                  <div>
                    <span className="text-sm font-medium text-gray-500">Skills Found:</span>
                    <span className="ml-2 text-sm text-gray-900">{userProfile.skills?.length || 0}</span>
                  </div>
                  <div>
                    <span className="text-sm font-medium text-gray-500">Experience:</span>
                    <span className="ml-2 text-sm text-gray-900">{userProfile.experience_years} years</span>
                  </div>
                  <div>
                    <span className="text-sm font-medium text-gray-500">Education:</span>
                    <span className="ml-2 text-sm text-gray-900">{userProfile.education_level}</span>
                  </div>
                  {userProfile.skills && userProfile.skills.length > 0 && (
                    <div>
                      <span className="text-sm font-medium text-gray-500">Top Skills:</span>
                      <div className="mt-2 flex flex-wrap gap-1">
                        {userProfile.skills.slice(0, 10).map((skill, index) => (
                          <span key={index} className="px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded-full">
                            {skill}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              </div>
            )}
          </div>

          {/* Results Section */}
          <div className="space-y-6">
            <JobRecommendations 
              recommendations={recommendations}
              loading={loading}
              locationInfo={enhancedAnalysis?.location_info}
            />
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="bg-white border-t mt-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="text-center text-sm text-gray-600">
            <p>© 2024 CareerSync. Enhanced AI Resume Analysis & Job Matching Platform.</p>
          </div>
        </div>
      </footer>
    </div>
  );
}

export default App;
