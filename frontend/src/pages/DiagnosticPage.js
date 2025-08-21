import React, { useState, useEffect, useMemo } from 'react';
import axios from 'axios';

const DiagnosticPage = () => {
  const [apiStatus, setApiStatus] = useState(null);
  const [apiDebugInfo, setApiDebugInfo] = useState(null);
  const [endpointStatuses, setEndpointStatuses] = useState({});
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(true);
  
  // The base URL used by the frontend for API calls
  const baseUrl = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1';
  
  // Endpoints to test - wrapped in useMemo to avoid dependency array issues
  const endpoints = useMemo(() => [
    {name: 'Health', path: '/health'},
    {name: 'Debug Info', path: '/health/debug'},
    {name: 'Movies', path: '/movies/'},
    {name: 'Trending', path: '/recommendations/trending'}
  ], []);

  useEffect(() => {
    const checkApiStatus = async () => {
      try {
        setLoading(true);
        
        // Basic health check
        const healthResponse = await axios.get(`${baseUrl}/health`);
        setApiStatus(healthResponse.data);
        
        // Debug info
        try {
          const debugResponse = await axios.get(`${baseUrl}/health/debug`);
          setApiDebugInfo(debugResponse.data);
        } catch (debugError) {
          console.log('Debug info not available', debugError);
        }
        
        // Check each endpoint
        const statuses = {};
        
        for (const endpoint of endpoints) {
          try {
            const start = Date.now();
            const response = await axios.get(`${baseUrl}${endpoint.path}`);
            const time = Date.now() - start;
            
            statuses[endpoint.name] = { 
              status: 'success', 
              time: `${time}ms`,
              statusCode: response.status,
              data: response.data 
            };
          } catch (e) {
            statuses[endpoint.name] = { 
              status: 'error', 
              message: e.message, 
              statusCode: e.response?.status
            };
          }
        }
        
        setEndpointStatuses(statuses);
        
      } catch (e) {
        setError(`API connection error: ${e.message}`);
        console.error('API connection error:', e);
      } finally {
        setLoading(false);
      }
    };
    
    checkApiStatus();
  }, [baseUrl, endpoints]);

  if (loading) {
    return (
      <div className="container mx-auto px-4 py-8">
        <h1 className="text-3xl font-bold mb-6">API Diagnostic Tool</h1>
        <div className="flex justify-center">
          <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-primary-500"></div>
        </div>
      </div>
    );
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-6">API Diagnostic Tool</h1>
      
      {/* API Connection Status */}
      <div className="bg-dark-800 p-6 rounded-lg mb-6">
        <h2 className="text-xl font-semibold mb-4">API Connection Status</h2>
        
        {error ? (
          <div className="bg-red-500/10 border border-red-500 text-white p-4 rounded-md">
            {error}
          </div>
        ) : (
          <div className="bg-green-500/10 border border-green-500 text-white p-4 rounded-md">
            API is connected
          </div>
        )}
        
        <div className="mt-4">
          <p><strong>Base URL:</strong> {baseUrl}</p>
          {apiStatus && (
            <div className="mt-2">
              <p><strong>API Status:</strong> {JSON.stringify(apiStatus)}</p>
            </div>
          )}
        </div>
      </div>
      
      {/* Endpoint Tests */}
      <div className="bg-dark-800 p-6 rounded-lg mb-6">
        <h2 className="text-xl font-semibold mb-4">Endpoint Tests</h2>
        
        <div className="grid gap-4">
          {Object.entries(endpointStatuses).map(([name, data]) => (
            <div 
              key={name} 
              className={`p-4 rounded-md ${
                data.status === 'success' ? 'bg-green-500/10 border border-green-500' : 'bg-red-500/10 border border-red-500'
              }`}
            >
              <h3 className="font-medium mb-1">{name}</h3>
              <div className="text-sm">
                <p><strong>Status:</strong> {data.status}</p>
                {data.time && <p><strong>Response Time:</strong> {data.time}</p>}
                {data.statusCode && <p><strong>Status Code:</strong> {data.statusCode}</p>}
                {data.message && <p><strong>Error:</strong> {data.message}</p>}
              </div>
            </div>
          ))}
        </div>
      </div>
      
      {/* Debug Info */}
      {apiDebugInfo && (
        <div className="bg-dark-800 p-6 rounded-lg">
          <h2 className="text-xl font-semibold mb-4">API Debug Information</h2>
          <pre className="bg-dark-900 p-4 rounded overflow-auto max-h-96">
            {JSON.stringify(apiDebugInfo, null, 2)}
          </pre>
        </div>
      )}
    </div>
  );
};

export default DiagnosticPage;
