import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';

interface SearchResult {
  id: string;
  title: string;
  module: 'SWIFT-R' | 'SWIFT-C' | 'SWIFT-G';
  date: string;
  evidenceScore: number;
  specialty: string;
  summary: string;
}

const SearchResults: React.FC = () => {
  const [isLoading, setIsLoading] = useState(true);
  const [results, setResults] = useState<SearchResult[]>([]);
  const [filters, setFilters] = useState({
    module: '',
    dateRange: '',
    evidenceScore: '',
    specialty: ''
  });
  const [sortBy, setSortBy] = useState('date');

  useEffect(() => {
    // Simulate API call to fetch search results
    setTimeout(() => {
      const mockResults: SearchResult[] = [
        {
          id: '1',
          title: 'Chest X-ray Analysis',
          module: 'SWIFT-R',
          date: '2023-06-15',
          evidenceScore: 85,
          specialty: 'Radiology',
          summary: 'Analysis of chest X-ray showing mild cardiomegaly with no acute findings.'
        },
        {
          id: '2',
          title: 'Type 2 Diabetes Management',
          module: 'SWIFT-C',
          date: '2023-06-10',
          evidenceScore: 92,
          specialty: 'Endocrinology',
          summary: 'Clinical assessment and treatment recommendations for Type 2 Diabetes.'
        },
        {
          id: '3',
          title: 'Acute Stroke Management',
          module: 'SWIFT-G',
          date: '2023-06-05',
          evidenceScore: 88,
          specialty: 'Neurology',
          summary: 'Guidelines for acute ischemic stroke management and secondary prevention.'
        }
      ];
      setResults(mockResults);
      setIsLoading(false);
    }, 1000);
  }, []);

  const handleFilterChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    const { name, value } = e.target;
    setFilters(prev => ({ ...prev, [name]: value }));
  };

  const handleSortChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    setSortBy(e.target.value);
  };

  const getModuleColor = (module: string) => {
    switch (module) {
      case 'SWIFT-R': return 'bg-blue-100 text-blue-800';
      case 'SWIFT-C': return 'bg-green-100 text-green-800';
      case 'SWIFT-G': return 'bg-purple-100 text-purple-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const getScoreColor = (score: number) => {
    if (score >= 90) return 'text-green-600';
    if (score >= 70) return 'text-yellow-600';
    return 'text-red-600';
  };

  const getModuleLink = (result: SearchResult) => {
    switch (result.module) {
      case 'SWIFT-R': return `/swift-r-results/${result.id}`;
      case 'SWIFT-C': return `/swift-c-results/${result.id}`;
      case 'SWIFT-G': return `/swift-g-results/${result.id}`;
      default: return '#';
    }
  };

  return (
    <div className="container mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-6">Search Results</h1>
      
      <div className="bg-white rounded-lg shadow-md p-6 mb-8">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Module</label>
            <select
              name="module"
              value={filters.module}
              onChange={handleFilterChange}
              className="w-full border border-gray-300 rounded-md px-3 py-2"
            >
              <option value="">All Modules</option>
              <option value="SWIFT-R">SWIFT-R</option>
              <option value="SWIFT-C">SWIFT-C</option>
              <option value="SWIFT-G">SWIFT-G</option>
            </select>
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Date Range</label>
            <select
              name="dateRange"
              value={filters.dateRange}
              onChange={handleFilterChange}
              className="w-full border border-gray-300 rounded-md px-3 py-2"
            >
              <option value="">All Time</option>
              <option value="today">Today</option>
              <option value="week">This Week</option>
              <option value="month">This Month</option>
              <option value="year">This Year</option>
            </select>
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Evidence Score</label>
            <select
              name="evidenceScore"
              value={filters.evidenceScore}
              onChange={handleFilterChange}
              className="w-full border border-gray-300 rounded-md px-3 py-2"
            >
              <option value="">All Scores</option>
              <option value="high">High (90+)</option>
              <option value="medium">Medium (70-89)</option>
              <option value="low">Low (Below 70)</option>
            </select>
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Specialty</label>
            <select
              name="specialty"
              value={filters.specialty}
              onChange={handleFilterChange}
              className="w-full border border-gray-300 rounded-md px-3 py-2"
            >
              <option value="">All Specialties</option>
              <option value="Radiology">Radiology</option>
              <option value="Cardiology">Cardiology</option>
              <option value="Neurology">Neurology</option>
              <option value="Endocrinology">Endocrinology</option>
              <option value="Oncology">Oncology</option>
            </select>
          </div>
        </div>
        
        <div className="flex justify-between items-center">
          <div className="text-sm text-gray-600">
            {results.length} results found
          </div>
          
          <div className="flex items-center">
            <span className="text-sm text-gray-700 mr-2">Sort by:</span>
            <select
              value={sortBy}
              onChange={handleSortChange}
              className="border border-gray-300 rounded-md px-3 py-2"
            >
              <option value="date">Date (Newest)</option>
              <option value="score">Evidence Score</option>
              <option value="title">Title</option>
            </select>
          </div>
        </div>
      </div>
      
      {isLoading ? (
        <div className="grid grid-cols-1 gap-4">
          {[1, 2, 3].map(i => (
            <div key={i} className="bg-white rounded-lg shadow-md p-6 animate-pulse">
              <div className="h-4 bg-gray-200 rounded w-1/4 mb-2"></div>
              <div className="h-6 bg-gray-200 rounded w-3/4 mb-4"></div>
              <div className="h-4 bg-gray-200 rounded w-1/2 mb-2"></div>
              <div className="h-4 bg-gray-200 rounded w-full mb-2"></div>
              <div className="h-4 bg-gray-200 rounded w-2/3"></div>
            </div>
          ))}
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-4">
          {results.map(result => (
            <Link 
              to={getModuleLink(result)}
              key={result.id} 
              className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition-shadow"
            >
              <div className="flex justify-between items-start mb-2">
                <div>
                  <span className={`inline-block px-2 py-1 rounded-full text-xs font-semibold mr-2 ${getModuleColor(result.module)}`}>
                    {result.module}
                  </span>
                  <span className="text-sm text-gray-600">{result.date}</span>
                </div>
                <div className={`font-semibold ${getScoreColor(result.evidenceScore)}`}>
                  Score: {result.evidenceScore}%
                </div>
              </div>
              
              <h2 className="text-xl font-semibold mb-2">{result.title}</h2>
              <p className="text-gray-600 mb-2">Specialty: {result.specialty}</p>
              <p className="text-gray-700">{result.summary}</p>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
};

export default SearchResults;