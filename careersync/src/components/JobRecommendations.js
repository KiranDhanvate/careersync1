import React, { useState } from 'react';
import { 
  Briefcase, 
  MapPin, 
  Building2, 
  ExternalLink, 
  TrendingUp, 
  CheckCircle, 
  AlertTriangle,
  Loader2,
  Star,
  DollarSign,
  Clock
} from 'lucide-react';
import Toast from './Toast';
import EnhancedJobCard from './EnhancedJobCard';

const JobRecommendations = ({ recommendations, loading, locationInfo }) => {
  const [toast, setToast] = useState({ isVisible: false, message: '', type: 'info' });
  const [locationFilter, setLocationFilter] = useState('all');

  // Filter recommendations by location
  const filteredRecommendations = locationFilter === 'all' 
    ? recommendations 
    : recommendations.filter(rec => 
        rec.job.location && rec.job.location.toLowerCase().includes(locationFilter.toLowerCase())
      );

  // Function to show toast notification
  const showToast = (message, type = 'info') => {
    setToast({ isVisible: true, message, type });
  };

  // Function to handle job application link clicks
  const handleApplyClick = (jobUrl, jobTitle, company, site) => {
    if (jobUrl && jobUrl !== '#' && jobUrl.includes('http')) {
      // Open real job URL in new tab
      window.open(jobUrl, '_blank', 'noopener,noreferrer');
      
      // Show specific site feedback
      const siteNames = {
        'linkedin': 'LinkedIn',
        'indeed': 'Indeed',
        'naukri': 'Naukri.com',
        'glassdoor': 'Glassdoor'
      };
      const siteName = siteNames[site] || 'job board';
      showToast(`🚀 Opening ${jobTitle} on ${siteName}`, 'success');
    } else {
      // Fallback to Google search
      const searchQuery = `${jobTitle} ${company} jobs`.replace(/\s+/g, '+');
      const fallbackUrl = `https://www.google.com/search?q=${searchQuery}`;
      window.open(fallbackUrl, '_blank', 'noopener,noreferrer');
      showToast(`🔍 Searching for ${jobTitle} opportunities`, 'info');
    }
  };

  if (loading) {
    return (
      <div className="bg-white rounded-xl shadow-sm p-8">
        <div className="text-center space-y-4">
          <div className="relative">
            <Loader2 className="h-12 w-12 text-primary-500 animate-spin mx-auto" />
            <div className="absolute -top-1 -right-1 w-4 h-4 bg-blue-500 rounded-full animate-pulse"></div>
          </div>
          <div>
            <h3 className="text-lg font-semibold text-gray-900">🧠 CareerSync AI Processing</h3>
            <p className="text-gray-600 mt-2">
              ⚡ Connecting to backend API • Scraping real jobs • Analyzing resume...
            </p>
            <p className="text-gray-500 text-sm mt-1">
              🔄 JobSpy scraping • 🎯 ConvFM matching • 📊 Ranking by relevance
            </p>
          </div>
          
          <div className="flex justify-center space-x-4 text-xs text-gray-500">
            <div className="flex items-center space-x-1">
              <div className="w-2 h-2 bg-blue-400 rounded-full animate-bounce"></div>
              <span>Job Scraping</span>
            </div>
            <div className="flex items-center space-x-1">
              <div className="w-2 h-2 bg-purple-400 rounded-full animate-bounce" style={{animationDelay: '0.1s'}}></div>
              <span>ConvFM Analysis</span>
            </div>
            <div className="flex items-center space-x-1">
              <div className="w-2 h-2 bg-green-400 rounded-full animate-bounce" style={{animationDelay: '0.2s'}}></div>
              <span>Ranking Results</span>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (!recommendations || recommendations.length === 0) {
    return (
      <div className="bg-white rounded-xl shadow-sm p-8">
        <div className="text-center space-y-4">
          <Briefcase className="h-12 w-12 text-gray-400 mx-auto" />
          <div>
            <h3 className="text-lg font-semibold text-gray-900">Ready to Find Jobs</h3>
            <p className="text-gray-600 mt-2">
              Upload your resume to get personalized job recommendations powered by AI.
            </p>
          </div>
        </div>
      </div>
    );
  }

  const getMatchScoreColor = (score) => {
    if (score >= 0.8) return 'text-green-600 bg-green-100';
    if (score >= 0.6) return 'text-yellow-600 bg-yellow-100';
    return 'text-orange-600 bg-orange-100';
  };

  const getMatchScoreIcon = (score) => {
    if (score >= 0.8) return <CheckCircle className="h-4 w-4" />;
    if (score >= 0.6) return <TrendingUp className="h-4 w-4" />;
    return <AlertTriangle className="h-4 w-4" />;
  };

  return (
    <>
      <Toast
        message={toast.message}
        type={toast.type}
        isVisible={toast.isVisible}
        onClose={() => setToast({ ...toast, isVisible: false })}
      />
      <div className="space-y-6">
        {/* Results Header */}
      <div className="bg-white rounded-xl shadow-sm p-6">
        <div className="flex items-center justify-between">
          <div>
            <div className="flex items-center space-x-3">
              <h2 className="text-xl font-semibold text-gray-900">Job Recommendations</h2>
              {recommendations.length > 0 && recommendations[0].processing_info?.classification_engine && (
                <span className="px-3 py-1 bg-gradient-to-r from-green-500 to-blue-500 text-white text-xs font-medium rounded-full animate-pulse">
                  🎯 SMART CLASSIFICATION
                </span>
              )}
              {recommendations.length > 0 && recommendations[0].processing_info?.model_type?.includes('ConvFM') && (
                <span className="px-3 py-1 bg-gradient-to-r from-blue-500 to-purple-500 text-white text-xs font-medium rounded-full animate-pulse">
                  🧠 LIVE AI MATCHING
                </span>
              )}
            </div>
            <p className="text-gray-600 mt-1">
              Found {recommendations.length} jobs matching your profile
              {recommendations.length > 0 && recommendations[0].processing_info?.jobs_scraped && (
                <span className="text-blue-600 font-medium"> • {recommendations[0].processing_info.jobs_scraped} scraped from real job boards</span>
              )}
            </p>
          </div>
          <div className="flex items-center space-x-2 text-green-600">
            <Star className="h-5 w-5" />
            <span className="font-medium">
              {recommendations.length > 0 ? `${recommendations[0].match_percentage || Math.round((recommendations[0].match_score || 0) * 100)}%` : '0%'} Best Match
            </span>
          </div>
        </div>
        
        {/* CareerSync System Status */}
        <div className="mt-4 p-4 bg-gradient-to-r from-blue-50 to-purple-50 rounded-lg border border-blue-200 shadow-sm">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <CheckCircle className="h-5 w-5 text-blue-500" />
              <span className="text-sm font-bold text-blue-700">
                {recommendations.length > 0 && recommendations[0].processing_info?.classification_engine 
                  ? '🎯 Classification Engine + JobSpy Active'
                  : recommendations.length > 0 && recommendations[0].processing_info?.model_type?.includes('ConvFM') 
                    ? '🧠 ConvFM + JobSpy Active' 
                    : '🚀 CareerSync Active'}
              </span>
            </div>
            <div className="flex items-center space-x-2">
              <div className="w-2 h-2 bg-blue-400 rounded-full animate-pulse"></div>
              <span className="text-xs text-blue-600 font-medium">
                {recommendations.length > 0 && recommendations[0].processing_info?.model_type?.includes('ConvFM') 
                  ? 'BACKEND' 
                  : 'HYBRID'}
              </span>
            </div>
          </div>
          
          <div className="mt-3 grid grid-cols-1 md:grid-cols-2 gap-3">
            <div className="space-y-2">
              <p className="text-xs text-blue-600 font-medium">
                ⚡ Active Features:
              </p>
              <div className="flex flex-wrap gap-2">
                {recommendations.length > 0 && recommendations[0].processing_info?.classification_engine ? (
                  <>
                    <span className="px-2 py-1 bg-green-100 text-green-700 text-xs rounded-full">Smart Classification</span>
                    <span className="px-2 py-1 bg-blue-100 text-blue-700 text-xs rounded-full">Job Title Priority</span>
                    <span className="px-2 py-1 bg-purple-100 text-purple-700 text-xs rounded-full">Category Matching</span>
                  </>
                ) : (
                  <>
                    <span className="px-2 py-1 bg-blue-100 text-blue-700 text-xs rounded-full">Real Job Scraping</span>
                    <span className="px-2 py-1 bg-green-100 text-green-700 text-xs rounded-full">Skill-Based Matching</span>
                    <span className="px-2 py-1 bg-purple-100 text-purple-700 text-xs rounded-full">Experience Validation</span>
                  </>
                )}
              </div>
            </div>
            
            <div className="space-y-2">
              <p className="text-xs text-blue-600 font-medium">
                🌐 Data Sources:
              </p>
              <div className="flex flex-wrap gap-2">
                <>
                  <span className="px-2 py-1 bg-blue-100 text-blue-700 text-xs rounded-full">LinkedIn</span>
                  <span className="px-2 py-1 bg-green-100 text-green-700 text-xs rounded-full">Indeed</span>
                  <span className="px-2 py-1 bg-purple-100 text-purple-700 text-xs rounded-full">Glassdoor</span>
                </>
              </div>
            </div>
          </div>
          
          <div className="mt-3 flex items-center justify-between text-xs text-gray-600">
            <span>🎯 Match Threshold: 30%</span>
            <span>🔄 Real-time Processing</span>
            <span>📊 JobSpy Ready</span>
          </div>
        </div>
        
        {/* Location Filter */}
        {locationInfo && locationInfo.available_locations && locationInfo.available_locations.length > 1 && (
          <div className="mt-4 p-3 bg-gray-50 rounded-lg border">
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-3">
                <MapPin className="h-4 w-4 text-gray-600" />
                <span className="text-sm font-medium text-gray-700">Filter by Location:</span>
                <select 
                  value={locationFilter} 
                  onChange={(e) => setLocationFilter(e.target.value)}
                  className="text-sm border border-gray-300 rounded px-2 py-1 bg-white"
                >
                  <option value="all">All Locations ({recommendations.length})</option>
                  {locationInfo.available_locations.map((location, idx) => {
                    const count = recommendations.filter(rec => 
                      rec.job.location && rec.job.location.toLowerCase().includes(location.toLowerCase())
                    ).length;
                    return (
                      <option key={idx} value={location}>
                        {location} ({count})
                      </option>
                    );
                  })}
                </select>
              </div>
              <div className="text-xs text-gray-500">
                {locationFilter === 'all' 
                  ? `Showing all ${recommendations.length} jobs` 
                  : `Showing ${filteredRecommendations.length} jobs in ${locationFilter}`
                }
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Processing Info */}
      {recommendations.length > 0 && (
        <div className="bg-white rounded-xl shadow-sm p-4 border">
          <h3 className="text-sm font-semibold text-gray-900 mb-3">📊 Processing Summary</h3>
          
          {/* Backend Processing Stats */}
          {recommendations[0].processing_info && (
            <div className="mb-4 p-3 bg-blue-50 rounded-lg border border-blue-200">
              <h4 className="text-sm font-medium text-blue-800 mb-2">🧠 Backend Processing:</h4>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-3 text-xs text-blue-700">
                <div>Model: {recommendations[0].processing_info.model_type}</div>
                <div>Skills Found: {recommendations[0].processing_info.skills_extracted || 0}</div>
                <div>Jobs Scraped: {recommendations[0].processing_info.jobs_scraped || 0}</div>
                <div>Jobs Analyzed: {recommendations[0].processing_info.jobs_analyzed || 0}</div>
              </div>
            </div>
          )}
          
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
            <div className="text-center">
              <div className="text-2xl font-bold text-blue-600">{recommendations.length}</div>
              <div className="text-gray-600">Matches Found</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-green-600">
                {recommendations.filter(r => r.job.job_url && r.job.job_url.includes('http')).length}
              </div>
              <div className="text-gray-600">Real Job URLs</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-purple-600">
                {new Set(recommendations.map(r => r.job.site)).size}
              </div>
              <div className="text-gray-600">Job Sources</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-orange-600">
                {recommendations.filter(r => r.job.salary).length}
              </div>
              <div className="text-gray-600">With Salary Info</div>
            </div>
          </div>
          
          <div className="mt-4 flex flex-wrap gap-2">
            <span className="text-xs text-gray-500">Job Sources:</span>
            {Array.from(new Set(recommendations.map(r => r.job.site))).map(site => (
              <span key={site} className={`text-xs px-2 py-1 rounded-full font-medium ${
                site === 'linkedin' ? 'bg-blue-100 text-blue-800' :
                site === 'indeed' ? 'bg-green-100 text-green-800' :
                site === 'naukri' ? 'bg-purple-100 text-purple-800' :
                site === 'glassdoor' ? 'bg-teal-100 text-teal-800' :
                'bg-gray-100 text-gray-800'
              }`}>
                {site?.charAt(0).toUpperCase() + site?.slice(1)}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Enhanced Job Cards */}
      <div className="space-y-6">
        {filteredRecommendations.map((rec, index) => (
          <EnhancedJobCard
            key={index}
            match={rec}
            index={index}
            onApplyClick={handleApplyClick}
          />
        ))}
      </div>

      {/* Load More Button (if needed) */}
      {recommendations.length >= 10 && (
        <div className="text-center">
          <button className="px-6 py-2 border border-gray-300 text-gray-700 rounded-md hover:bg-gray-50 transition-colors">
            Load More Jobs
          </button>
        </div>
      )}
      </div>
    </>
  );
};

export default JobRecommendations;
