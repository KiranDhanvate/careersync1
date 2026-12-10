import React, { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, FileText, MapPin, Briefcase, Loader2, AlertCircle, CheckCircle } from 'lucide-react';
import { processResumeWithClassification } from '../services/resumeService';

const ResumeUpload = ({ onRecommendationsReceived, onLoadingStart }) => {
  const [file, setFile] = useState(null);
  const [jobTitle, setJobTitle] = useState('');
  const [location, setLocation] = useState('India');
  const [resultsWanted, setResultsWanted] = useState(20);
  // FIXED: Proper state management for site selection
  const [siteNames, setSiteNames] = useState(['linkedin', 'indeed']);
  const [error, setError] = useState('');
  const [processing, setProcessing] = useState(false);

  const onDrop = useCallback((acceptedFiles) => {
    const uploadedFile = acceptedFiles[0];
    if (uploadedFile) {
      setFile(uploadedFile);
      setError('');
      setProcessing(false);
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
      'application/msword': ['.doc']
    },
    maxFiles: 1,
    onDropRejected: () => {
      setError('Please upload a valid PDF or Word document');
    }
  });

  // FIXED: Proper site selection handler
  const handleSiteToggle = (site) => {
    setSiteNames(prev => {
      if (prev.includes(site)) {
        // Remove site
        const newSites = prev.filter(s => s !== site);
        // Ensure at least one site is selected
        return newSites.length > 0 ? newSites : prev;
      } else {
        // Add site
        return [...prev, site];
      }
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    // Validation
    if (!file) {
      setError('Please upload a resume file');
      return;
    }

    if (!location.trim()) {
      setError('Please enter a location');
      return;
    }

    if (siteNames.length === 0) {
      setError('Please select at least one job site');
      return;
    }

    setError('');
    setProcessing(true);
    onLoadingStart();

    try {
      const formData = new FormData();
      formData.append('resume', file);
      formData.append('job_title', jobTitle || '');
      formData.append('location', location);
      formData.append('results_wanted', resultsWanted.toString());
      
      // FIXED: Properly serialize site names
      console.log('🎯 Selected sites before submission:', siteNames);
      formData.append('site_name', JSON.stringify(siteNames));
      
      // Log for debugging
      console.log('📋 Form data being sent:');
      console.log('  - job_title:', jobTitle || '(empty)');
      console.log('  - location:', location);
      console.log('  - results_wanted:', resultsWanted);
      console.log('  - site_name:', JSON.stringify(siteNames));
      
      const result = await processResumeWithClassification(formData);
      
      onRecommendationsReceived(result);
      setProcessing(false);
    } catch (err) {
      console.error('❌ Error processing resume:', err);
      setError(err.message || 'Failed to process resume. Please try again.');
      setProcessing(false);
    }
  };

  const removeFile = () => {
    setFile(null);
    setError('');
    setProcessing(false);
  };

  // Available job sites
  const availableSites = [
    { id: 'linkedin', name: 'LinkedIn', color: 'blue' },
    { id: 'indeed', name: 'Indeed', color: 'green' },
    { id: 'glassdoor', name: 'Glassdoor', color: 'teal' }
  ];

  return (
    <div className="space-y-6">
      {/* File Upload Area */}
      <div
        {...getRootProps()}
        className={`border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors ${
          isDragActive
            ? 'border-primary-500 bg-primary-50'
            : file
            ? 'border-green-300 bg-green-50'
            : 'border-gray-300 hover:border-primary-400 hover:bg-gray-50'
        }`}
      >
        <input {...getInputProps()} />
        
        {file ? (
          <div className="space-y-3">
            <FileText className="h-12 w-12 text-green-500 mx-auto" />
            <div>
              <p className="text-sm font-medium text-gray-900">{file.name}</p>
              <p className="text-xs text-gray-500">
                {(file.size / 1024 / 1024).toFixed(2)} MB
              </p>
            </div>
            <button
              type="button"
              onClick={(e) => {
                e.stopPropagation();
                removeFile();
              }}
              className="text-sm text-red-600 hover:text-red-800"
            >
              Remove file
            </button>
          </div>
        ) : (
          <div className="space-y-3">
            <Upload className="h-12 w-12 text-gray-400 mx-auto" />
            <div>
              <p className="text-lg font-medium text-gray-900">
                {isDragActive ? 'Drop your resume here' : 'Upload your resume'}
              </p>
              <p className="text-sm text-gray-500">
                Drag & drop or click to browse • PDF, DOC, DOCX
              </p>
            </div>
          </div>
        )}
      </div>

      {/* Form Fields */}
      <form onSubmit={handleSubmit} className="space-y-4">
        {/* Job Title Input */}
        <div>
          <label htmlFor="jobTitle" className="block text-sm font-medium text-gray-700 mb-2">
            <Briefcase className="h-4 w-4 inline mr-1" />
            Desired Job Title (Optional)
          </label>
          <input
            type="text"
            id="jobTitle"
            value={jobTitle}
            onChange={(e) => setJobTitle(e.target.value)}
            placeholder="e.g., Python Developer, Full Stack Engineer"
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
          />
          <p className="text-xs text-gray-500 mt-1">
            Leave empty to search based on your resume category
          </p>
        </div>

        {/* Location Input */}
        <div>
          <label htmlFor="location" className="block text-sm font-medium text-gray-700 mb-2">
            <MapPin className="h-4 w-4 inline mr-1" />
            Location *
          </label>
          <input
            type="text"
            id="location"
            value={location}
            onChange={(e) => setLocation(e.target.value)}
            placeholder="e.g., India, Bangalore, Mumbai"
            required
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
          />
        </div>

        {/* Results Wanted */}
        <div>
          <label htmlFor="resultsWanted" className="block text-sm font-medium text-gray-700 mb-2">
            Number of Jobs
          </label>
          <select
            id="resultsWanted"
            value={resultsWanted}
            onChange={(e) => setResultsWanted(parseInt(e.target.value))}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
          >
            <option value={10}>10 jobs</option>
            <option value={20}>20 jobs (Recommended)</option>
            <option value={30}>30 jobs</option>
            <option value={50}>50 jobs</option>
          </select>
        </div>

        {/* FIXED: Job Sites Selection */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-3">
            Job Sites * <span className="text-xs text-gray-500">(Select at least one)</span>
          </label>
          <div className="space-y-3">
            {availableSites.map(site => {
              const isSelected = siteNames.includes(site.id);
              const isOnlySelected = isSelected && siteNames.length === 1;
              
              return (
                <label
                  key={site.id}
                  className={`flex items-center justify-between p-3 border rounded-lg cursor-pointer transition-all ${
                    isSelected
                      ? `bg-${site.color}-50 border-${site.color}-300`
                      : 'bg-white border-gray-200 hover:border-gray-300'
                  } ${isOnlySelected ? 'opacity-75' : ''}`}
                >
                  <div className="flex items-center">
                    <input
                      type="checkbox"
                      checked={isSelected}
                      onChange={() => handleSiteToggle(site.id)}
                      disabled={isOnlySelected}
                      className={`mr-3 h-4 w-4 text-${site.color}-600 focus:ring-${site.color}-500 border-gray-300 rounded`}
                    />
                    <div>
                      <span className={`text-sm font-medium ${isSelected ? `text-${site.color}-900` : 'text-gray-700'}`}>
                        {site.name}
                      </span>
                      {isOnlySelected && (
                        <span className="ml-2 text-xs text-gray-500">(Required - at least one site must be selected)</span>
                      )}
                    </div>
                  </div>
                  {isSelected && (
                    <CheckCircle className={`h-5 w-5 text-${site.color}-600`} />
                  )}
                </label>
              );
            })}
          </div>
          <p className="text-xs text-gray-500 mt-2">
            Selected: {siteNames.map(s => availableSites.find(site => site.id === s)?.name).join(', ')}
          </p>
        </div>

        {/* Error Message */}
        {error && (
          <div className="flex items-center space-x-2 text-red-600 bg-red-50 p-3 rounded-md border border-red-200">
            <AlertCircle className="h-4 w-4 flex-shrink-0" />
            <span className="text-sm">{error}</span>
          </div>
        )}

        {/* Submit Button */}
        <button
          type="submit"
          disabled={processing || !file}
          className={`w-full flex items-center justify-center space-x-2 py-3 px-4 rounded-md font-medium transition-colors ${
            processing || !file
              ? 'bg-gray-300 text-gray-500 cursor-not-allowed'
              : 'bg-primary-600 text-white hover:bg-primary-700'
          }`}
        >
          {processing ? (
            <>
              <Loader2 className="h-4 w-4 animate-spin" />
              <span>Analyzing & Matching Jobs...</span>
            </>
          ) : (
            <>
              <Briefcase className="h-4 w-4" />
              <span>Get Smart Job Recommendations</span>
            </>
          )}
        </button>
      </form>

      {/* Processing Info */}
      {processing && (
        <div className="bg-blue-50 border border-blue-200 rounded-md p-4">
          <div className="flex items-start space-x-3">
            <Loader2 className="h-5 w-5 text-blue-500 animate-spin mt-0.5 flex-shrink-0" />
            <div className="text-sm text-blue-700">
              <p className="font-medium">Processing your resume...</p>
              <p className="mt-1">
                ✓ Parsing resume and extracting skills<br/>
                ✓ Classifying your profile category<br/>
                ✓ Scraping jobs from: {siteNames.map(s => availableSites.find(site => site.id === s)?.name).join(', ')}<br/>
                ✓ Matching jobs with your profile
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Feature Info */}
      <div className="bg-gradient-to-r from-blue-50 to-purple-50 rounded-lg p-4 border border-blue-200">
        <h4 className="text-sm font-semibold text-blue-900 mb-2">🎯 Smart Matching Features</h4>
        <ul className="text-xs text-blue-700 space-y-1">
          <li>✓ <strong>Profile Classification:</strong> Automatically categorizes your expertise</li>
          <li>✓ <strong>Job Title Priority:</strong> Matches based on your desired role first</li>
          <li>✓ <strong>Real-Time Scraping:</strong> Gets latest jobs from selected platforms</li>
          <li>✓ <strong>Smart Filtering:</strong> Shows only relevant opportunities</li>
          <li>✓ <strong>Match Scoring:</strong> Rates each job based on your qualifications</li>
        </ul>
      </div>
    </div>
  );
};

export default ResumeUpload;