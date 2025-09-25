import React, { useState } from 'react';

interface ResultSection {
  title: string;
  content: string[];
  isExpanded: boolean;
}

interface ModuleResultsProps {
  moduleType: 'SWIFT-R' | 'SWIFT-C' | 'SWIFT-G';
  title: string;
  sections: {
    title: string;
    content: string[];
  }[];
  evidenceScore: number;
  sources: {
    title: string;
    authors: string;
    journal: string;
    year: number;
    url?: string;
  }[];
  onExport: (format: 'pdf' | 'csv') => void;
}

const ModuleResults: React.FC<ModuleResultsProps> = ({
  moduleType,
  title,
  sections,
  evidenceScore,
  sources,
  onExport
}) => {
  const [resultSections, setResultSections] = useState<ResultSection[]>(
    sections.map(section => ({
      ...section,
      isExpanded: true
    }))
  );

  const toggleSection = (index: number) => {
    const updatedSections = [...resultSections];
    updatedSections[index].isExpanded = !updatedSections[index].isExpanded;
    setResultSections(updatedSections);
  };

  const getModuleColor = () => {
    switch (moduleType) {
      case 'SWIFT-R':
        return 'blue';
      case 'SWIFT-C':
        return 'green';
      case 'SWIFT-G':
        return 'purple';
      default:
        return 'blue';
    }
  };

  const color = getModuleColor();

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="flex justify-between items-center mb-6">
        <div>
          <span className={`inline-block px-3 py-1 rounded-full text-sm font-medium bg-${color}-100 text-${color}-800 dark:bg-${color}-900 dark:text-${color}-200 mb-2`}>
            {moduleType}
          </span>
          <h1 className="text-3xl font-bold text-gray-800 dark:text-white">{title}</h1>
        </div>
        
        <div className="flex space-x-2">
          <button
            onClick={() => onExport('pdf')}
            className="bg-gray-200 hover:bg-gray-300 dark:bg-gray-700 dark:hover:bg-gray-600 text-gray-800 dark:text-white px-4 py-2 rounded-lg flex items-center"
          >
            <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5 mr-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
            Export PDF
          </button>
          <button
            onClick={() => onExport('csv')}
            className="bg-gray-200 hover:bg-gray-300 dark:bg-gray-700 dark:hover:bg-gray-600 text-gray-800 dark:text-white px-4 py-2 rounded-lg flex items-center"
          >
            <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5 mr-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 10v6m0 0l-3-3m3 3l3-3M3 17V7a2 2 0 012-2h6l2 2h6a2 2 0 012 2v8a2 2 0 01-2 2H5a2 2 0 01-2-2z" />
            </svg>
            Export CSV
          </button>
        </div>
      </div>
      
      {/* Evidence Score */}
      <div className="bg-white dark:bg-gray-800 rounded-lg shadow-md p-6 mb-6">
        <div className="flex items-center justify-between">
          <h2 className="text-xl font-semibold text-gray-800 dark:text-white">Evidence & Reliability Score</h2>
          <div className="flex items-center">
            <div className="w-16 h-16 rounded-full flex items-center justify-center border-4 border-gray-200 dark:border-gray-700">
              <span className={`text-xl font-bold ${
                evidenceScore >= 0.8 ? 'text-green-600 dark:text-green-400' :
                evidenceScore >= 0.6 ? 'text-yellow-600 dark:text-yellow-400' :
                'text-red-600 dark:text-red-400'
              }`}>
                {Math.round(evidenceScore * 100)}%
              </span>
            </div>
          </div>
        </div>
        
        <div className="mt-4">
          <div className="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-2.5">
            <div 
              className={`h-2.5 rounded-full ${
                evidenceScore >= 0.8 ? 'bg-green-600' :
                evidenceScore >= 0.6 ? 'bg-yellow-600' :
                'bg-red-600'
              }`}
              style={{ width: `${evidenceScore * 100}%` }}
            ></div>
          </div>
          
          <div className="flex justify-between mt-2 text-sm text-gray-600 dark:text-gray-400">
            <span>Low</span>
            <span>Moderate</span>
            <span>High</span>
          </div>
        </div>
      </div>
      
      {/* Results Sections */}
      <div className="space-y-6">
        {resultSections.map((section, index) => (
          <div key={index} className="bg-white dark:bg-gray-800 rounded-lg shadow-md overflow-hidden">
            <div 
              className="flex justify-between items-center p-6 cursor-pointer"
              onClick={() => toggleSection(index)}
            >
              <h2 className="text-xl font-semibold text-gray-800 dark:text-white">{section.title}</h2>
              <button className="text-gray-500 dark:text-gray-400">
                {section.isExpanded ? (
                  <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 15l7-7 7 7" />
                  </svg>
                ) : (
                  <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                  </svg>
                )}
              </button>
            </div>
            
            {section.isExpanded && (
              <div className="px-6 pb-6">
                <ul className="space-y-3">
                  {section.content.map((item, itemIndex) => {
                    // Check if this is a critical action that should be highlighted
                    const isCritical = item.includes('CRITICAL') || item.includes('URGENT') || item.includes('IMPORTANT');
                    
                    return (
                      <li 
                        key={itemIndex} 
                        className={`flex items-start ${
                          isCritical ? 'bg-red-50 dark:bg-red-900/20 p-3 rounded border-l-4 border-red-500' : ''
                        }`}
                      >
                        <span className={`inline-block w-2 h-2 rounded-full mt-2 mr-3 ${
                          isCritical ? 'bg-red-500' : `bg-${color}-500`
                        }`}></span>
                        <span className={`${isCritical ? 'text-red-800 dark:text-red-200 font-medium' : 'text-gray-700 dark:text-gray-300'}`}>
                          {item}
                        </span>
                      </li>
                    );
                  })}
                </ul>
              </div>
            )}
          </div>
        ))}
      </div>
      
      {/* Sources */}
      <div className="bg-white dark:bg-gray-800 rounded-lg shadow-md p-6 mt-6">
        <h2 className="text-xl font-semibold text-gray-800 dark:text-white mb-4">Sources</h2>
        <div className="space-y-4">
          {sources.map((source, index) => (
            <div key={index} className="border-b border-gray-200 dark:border-gray-700 pb-4 last:border-0 last:pb-0">
              <h3 className="font-medium text-gray-800 dark:text-white">{source.title}</h3>
              <p className="text-sm text-gray-600 dark:text-gray-400">
                {source.authors} • {source.journal} • {source.year}
              </p>
              {source.url && (
                <a 
                  href={source.url} 
                  target="_blank" 
                  rel="noopener noreferrer"
                  className={`text-sm text-${color}-600 dark:text-${color}-400 hover:underline mt-1 inline-block`}
                >
                  View Source
                </a>
              )}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default ModuleResults;