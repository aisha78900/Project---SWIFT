import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';

interface RecentResult {
  id: string;
  title: string;
  module: 'SWIFT-R' | 'SWIFT-C' | 'SWIFT-G';
  date: string;
  score: number;
}

const Dashboard: React.FC = () => {
  const [recentResults, setRecentResults] = useState<RecentResult[]>([]);
  const [notifications, setNotifications] = useState<string[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    // Simulate fetching recent results
    setTimeout(() => {
      setRecentResults([
        { id: '1', title: 'Chest X-Ray Analysis', module: 'SWIFT-R', date: '2023-05-15', score: 0.92 },
        { id: '2', title: 'Diabetes Management', module: 'SWIFT-C', date: '2023-05-14', score: 0.88 },
        { id: '3', title: 'Hypertension Guidelines', module: 'SWIFT-G', date: '2023-05-12', score: 0.95 },
      ]);
      
      setNotifications([
        'New clinical guidelines for COVID-19 treatment available',
        'SWIFT-R module updated with improved image recognition',
        'New medical literature added to the database'
      ]);
      
      setIsLoading(false);
    }, 1000);
  }, []);

  const moduleCards = [
    {
      title: 'SWIFT-R',
      description: 'Synthesized Wisdom in Findings-based Radiology',
      icon: '📊',
      color: 'bg-blue-100 dark:bg-blue-900',
      link: '/swift-r'
    },
    {
      title: 'SWIFT-C',
      description: 'Synthesized Wisdom in Field Clinical Practice',
      icon: '🩺',
      color: 'bg-green-100 dark:bg-green-900',
      link: '/swift-c'
    },
    {
      title: 'SWIFT-G',
      description: 'Synthesized Wisdom in Framework-based Guidelines',
      icon: '📝',
      color: 'bg-purple-100 dark:bg-purple-900',
      link: '/swift-g'
    }
  ];

  return (
    <div className="container mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-8 text-gray-800 dark:text-white">SWIFT Medical Platform</h1>
      
      {/* Quick Links to Modules */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-10">
        {moduleCards.map((card, index) => (
          <Link 
            key={index} 
            to={card.link}
            className={`${card.color} rounded-lg p-6 shadow-md hover:shadow-lg transition-shadow duration-300`}
          >
            <div className="flex items-center mb-4">
              <span className="text-4xl mr-4">{card.icon}</span>
              <h2 className="text-2xl font-semibold text-gray-800 dark:text-white">{card.title}</h2>
            </div>
            <p className="text-gray-600 dark:text-gray-300">{card.description}</p>
          </Link>
        ))}
      </div>
      
      {/* Upload Document Button */}
      <div className="mb-10">
        <Link 
          to="/upload" 
          className="bg-blue-600 hover:bg-blue-700 text-white font-bold py-3 px-6 rounded-lg shadow-md flex items-center justify-center"
        >
          <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6 mr-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
          </svg>
          Upload New Document
        </Link>
      </div>
      
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Recent Results */}
        <div className="bg-white dark:bg-gray-800 rounded-lg shadow-md p-6">
          <h2 className="text-xl font-semibold mb-4 text-gray-800 dark:text-white">Recent Results</h2>
          
          {isLoading ? (
            <div className="animate-pulse space-y-4">
              {[1, 2, 3].map(i => (
                <div key={i} className="h-16 bg-gray-200 dark:bg-gray-700 rounded"></div>
              ))}
            </div>
          ) : (
            <div className="space-y-4">
              {recentResults.map(result => (
                <Link 
                  key={result.id} 
                  to={`/${result.module.toLowerCase()}/${result.id}`}
                  className="block bg-gray-50 dark:bg-gray-700 p-4 rounded hover:bg-gray-100 dark:hover:bg-gray-600 transition-colors"
                >
                  <div className="flex justify-between items-center">
                    <h3 className="font-medium text-gray-800 dark:text-white">{result.title}</h3>
                    <span className={`px-2 py-1 rounded text-xs font-medium ${
                      result.module === 'SWIFT-R' ? 'bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200' :
                      result.module === 'SWIFT-C' ? 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200' :
                      'bg-purple-100 text-purple-800 dark:bg-purple-900 dark:text-purple-200'
                    }`}>
                      {result.module}
                    </span>
                  </div>
                  <div className="flex justify-between mt-2 text-sm text-gray-500 dark:text-gray-400">
                    <span>{result.date}</span>
                    <span>Reliability: {(result.score * 100).toFixed(0)}%</span>
                  </div>
                </Link>
              ))}
            </div>
          )}
          
          <Link to="/history" className="block text-blue-600 dark:text-blue-400 mt-4 text-center">
            View All Results →
          </Link>
        </div>
        
        {/* Notifications */}
        <div className="bg-white dark:bg-gray-800 rounded-lg shadow-md p-6">
          <h2 className="text-xl font-semibold mb-4 text-gray-800 dark:text-white">Notifications</h2>
          
          {isLoading ? (
            <div className="animate-pulse space-y-4">
              {[1, 2, 3].map(i => (
                <div key={i} className="h-12 bg-gray-200 dark:bg-gray-700 rounded"></div>
              ))}
            </div>
          ) : (
            <div className="space-y-4">
              {notifications.map((notification, index) => (
                <div key={index} className="bg-gray-50 dark:bg-gray-700 p-4 rounded">
                  <p className="text-gray-800 dark:text-white">{notification}</p>
                  <p className="text-xs text-gray-500 dark:text-gray-400 mt-2">
                    {new Date(Date.now() - index * 86400000).toLocaleDateString()}
                  </p>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Dashboard;