import React, { useState } from 'react';
import { AlertCircle, CheckCircle, Loader2 } from 'lucide-react';

const APIDebugger = () => {
  const [status, setStatus] = useState('idle');
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const testAPI = async () => {
    setStatus('testing');
    setError(null);
    setResult(null);

    try {
      // Test health endpoint
      console.log('🧪 Testing API health...');
      const healthResponse = await fetch('http://localhost:5000/health');
      const healthData = await healthResponse.json();
      
      console.log('Health response:', healthData);

      if (healthResponse.ok) {
        // Test enhanced analysis endpoint
        console.log('🧪 Testing enhanced analysis...');
        const formData = new FormData();
        const blob = new Blob(['Senior Python Developer with Django Flask experience'], { type: 'text/plain' });
        formData.append('resume', blob, 'test_resume.txt');

        const analysisResponse = await fetch('http://localhost:5000/analyze-resume-enhanced', {
          method: 'POST',
          body: formData
        });

        const analysisData = await analysisResponse.json();
        console.log('Analysis response:', analysisData);

        setResult({
          health: healthData,
          analysis: analysisData,
          healthStatus: healthResponse.status,
          analysisStatus: analysisResponse.status
        });
        setStatus('success');
      } else {
        throw new Error(`Health check failed: ${healthResponse.status}`);
      }
    } catch (err) {
      console.error('API test failed:', err);
      setError(err.message);
      setStatus('error');
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-sm border p-6 mb-6">
      <h3 className="text-lg font-semibold text-gray-900 mb-4">🔧 API Debugger</h3>
      
      <button
        onClick={testAPI}
        disabled={status === 'testing'}
        className="flex items-center space-x-2 px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50"
      >
        {status === 'testing' ? (
          <Loader2 className="h-4 w-4 animate-spin" />
        ) : (
          <CheckCircle className="h-4 w-4" />
        )}
        <span>{status === 'testing' ? 'Testing API...' : 'Test Backend API'}</span>
      </button>

      {status === 'success' && result && (
        <div className="mt-4 p-4 bg-green-50 border border-green-200 rounded-md">
          <div className="flex items-center space-x-2 mb-2">
            <CheckCircle className="h-5 w-5 text-green-600" />
            <span className="font-medium text-green-800">API is working correctly!</span>
          </div>
          <div className="text-sm text-green-700">
            <p>✅ Health Status: {result.healthStatus} - {result.health.status}</p>
            <p>✅ Analysis Status: {result.analysisStatus} - {result.analysis.success ? 'Success' : 'Failed'}</p>
            {result.analysis.success && (
              <p>✅ Profile Category: {result.analysis.resume_analysis?.professional_profile?.profile_category?.primary_category || 'Unknown'}</p>
            )}
          </div>
        </div>
      )}

      {status === 'error' && error && (
        <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded-md">
          <div className="flex items-center space-x-2 mb-2">
            <AlertCircle className="h-5 w-5 text-red-600" />
            <span className="font-medium text-red-800">API Connection Failed</span>
          </div>
          <div className="text-sm text-red-700">
            <p>❌ Error: {error}</p>
            <p>💡 Make sure the backend server is running on http://localhost:5000</p>
            <p>💡 Check the browser console for more details</p>
          </div>
        </div>
      )}

      <div className="mt-4 text-xs text-gray-500">
        <p>This debugger tests the direct connection to the backend API.</p>
        <p>If this works but you still see dummy data, there might be an issue with the resume processing logic.</p>
      </div>
    </div>
  );
};

export default APIDebugger;
