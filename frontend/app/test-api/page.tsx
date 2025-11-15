'use client';

import { useState } from 'react';

export default function TestApiPage() {
  const [healthStatus, setHealthStatus] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const testBackendConnection = async () => {
    setLoading(true);
    setError(null);
    setHealthStatus(null);

    try {
      const response = await fetch('http://localhost:8000/health');

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      setHealthStatus(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to connect to backend');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen p-8 bg-gray-50">
      <div className="max-w-2xl mx-auto">
        <h1 className="text-3xl font-bold mb-6">Backend Connection Test</h1>

        <div className="bg-white rounded-lg shadow p-6 space-y-4">
          <p className="text-gray-600">
            Click the button below to test the connection to the FastAPI backend.
          </p>

          <button
            onClick={testBackendConnection}
            disabled={loading}
            className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
          >
            {loading ? 'Testing...' : 'Test Backend Connection'}
          </button>

          {error && (
            <div className="p-4 bg-red-50 border border-red-200 rounded-lg">
              <h3 className="font-semibold text-red-800 mb-2">Error:</h3>
              <p className="text-red-600">{error}</p>
              <p className="text-sm text-red-500 mt-2">
                Make sure the backend is running on http://localhost:8000
              </p>
            </div>
          )}

          {healthStatus && (
            <div className="p-4 bg-green-50 border border-green-200 rounded-lg">
              <h3 className="font-semibold text-green-800 mb-2">Success! Backend is running:</h3>
              <pre className="text-sm text-green-700 bg-green-100 p-3 rounded overflow-x-auto">
                {JSON.stringify(healthStatus, null, 2)}
              </pre>
            </div>
          )}

          <div className="mt-6 p-4 bg-blue-50 border border-blue-200 rounded-lg">
            <h3 className="font-semibold text-blue-800 mb-2">Testing Checklist:</h3>
            <ul className="list-disc list-inside space-y-1 text-blue-700 text-sm">
              <li>Backend running on http://localhost:8000</li>
              <li>Frontend running on http://localhost:3000</li>
              <li>CORS configured to allow localhost:3000</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
}
