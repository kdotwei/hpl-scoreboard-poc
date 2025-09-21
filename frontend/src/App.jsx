import { useState, useEffect } from 'react';
import axios from 'axios';

// Define the API endpoint URL. Make sure your FastAPI backend is running.
const API_URL = 'http://127.0.0.1:8000/api/v1/scoreboard';

function App() {
  const [scoreboardData, setScoreboardData] = useState(null);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(true);

  // useEffect hook to fetch data when the component mounts
  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        const response = await axios.get(API_URL);
        setScoreboardData(response.data);
        setError(null);
      } catch (err) {
        // A common error here will be a CORS error
        console.error("Fetch error:", err);
        setError("Failed to fetch scoreboard data. Check the console for more details. (Is the backend running and is CORS enabled?)");
        setScoreboardData(null);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []); // The empty dependency array means this effect runs once on mount

  return (
    <div className="min-h-screen bg-gray-900 text-white p-8">
      <div className="max-w-7xl mx-auto">
        <h1 className="text-4xl font-bold text-center mb-2 text-cyan-400">HPL Scoreboard</h1>
        <p className="text-center text-gray-400 mb-8">High-Performance Linpack Benchmark Rankings</p>

        {loading && <p className="text-center text-xl">Loading...</p>}
        {error && <p className="text-center text-xl text-red-500">{error}</p>}
        
        {scoreboardData && (
          <div className="overflow-x-auto shadow-lg rounded-lg">
            <p className="text-gray-400 mb-2">Total Entries: {scoreboardData.total_entries}</p>
            <table className="min-w-full divide-y divide-gray-700 bg-gray-800">
              <thead className="bg-gray-700">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Rank</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">User</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">GFLOPS</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Time (sec)</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Partition</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Job ID</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-600">
                {scoreboardData.entries.map((entry) => (
                  <tr key={entry.rank} className="hover:bg-gray-700 transition-colors">
                    <td className="px-6 py-4 whitespace-nowrap font-bold text-cyan-400">{entry.rank}</td>
                    <td className="px-6 py-4 whitespace-nowrap">{entry.job_info.username}</td>
                    <td className="px-6 py-4 whitespace-nowrap font-semibold">{entry.hpl_metric.gflops.toFixed(2)}</td>
                    <td className="px-6 py-4 whitespace-nowrap">{entry.hpl_metric.time_sec.toFixed(2)}</td>
                    <td className="px-6 py-4 whitespace-nowrap">{entry.job_info.partition}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-gray-400">{entry.job_info.job_id}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;