import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import ModuleResults from '../components/ModuleResults';

const SwiftRResults: React.FC = () => {
  const { id } = useParams<{ id?: string }>();
  const [isLoading, setIsLoading] = useState(true);
  const [resultData, setResultData] = useState<any>(null);

  useEffect(() => {
    // Simulate API call to fetch results
    setTimeout(() => {
      // Mock data for demonstration
      setResultData({
        title: "Chest X-Ray Analysis: Pneumonia Assessment",
        sections: [
          {
            title: "Key Findings",
            content: [
              "Bilateral patchy opacities in lower lung fields",
              "No evidence of pleural effusion",
              "Heart size within normal limits",
              "CRITICAL: Right lower lobe consolidation suggestive of bacterial pneumonia",
              "No pneumothorax identified",
              "Mild peribronchial thickening"
            ]
          },
          {
            title: "Radiological Interpretation",
            content: [
              "Findings consistent with community-acquired pneumonia",
              "Bacterial etiology most likely based on consolidation pattern",
              "Disease stage: Early consolidation phase",
              "Severity assessment: Moderate based on extent of involvement",
              "No evidence of complications such as effusion or empyema"
            ]
          },
          {
            title: "Clinical Applications",
            content: [
              "IMPORTANT: Antibiotic therapy recommended (community-acquired pneumonia protocol)",
              "Follow-up imaging in 2-3 weeks to confirm resolution",
              "Consider sputum culture if not responding to empiric therapy",
              "Oxygen saturation monitoring recommended",
              "No indication for chest tube or drainage procedures"
            ]
          }
        ],
        evidenceScore: 0.92,
        sources: [
          {
            title: "Radiological Patterns of Community-Acquired Pneumonia",
            authors: "Johnson M, Smith A, et al.",
            journal: "Journal of Thoracic Imaging",
            year: 2022,
            url: "https://example.com/journal1"
          },
          {
            title: "Correlation of Radiographic Findings with Clinical Outcomes in Pneumonia",
            authors: "Williams R, Chen L, et al.",
            journal: "Chest",
            year: 2021,
            url: "https://example.com/journal2"
          },
          {
            title: "Guidelines for Management of Community-Acquired Pneumonia",
            authors: "American Thoracic Society",
            journal: "American Journal of Respiratory and Critical Care Medicine",
            year: 2023,
            url: "https://example.com/journal3"
          }
        ]
      });
      setIsLoading(false);
    }, 1500);
  }, [id]);

  const handleExport = (format: 'pdf' | 'csv') => {
    console.log(`Exporting in ${format} format`);
    // Implementation for export functionality would go here
    alert(`Exporting results in ${format.toUpperCase()} format`);
  };

  if (isLoading) {
    return (
      <div className="container mx-auto px-4 py-8">
        <div className="animate-pulse">
          <div className="h-8 bg-gray-200 dark:bg-gray-700 rounded w-1/4 mb-4"></div>
          <div className="h-8 bg-gray-200 dark:bg-gray-700 rounded w-3/4 mb-8"></div>
          
          <div className="h-24 bg-gray-200 dark:bg-gray-700 rounded mb-6"></div>
          
          {[1, 2, 3].map(i => (
            <div key={i} className="mb-6">
              <div className="h-8 bg-gray-200 dark:bg-gray-700 rounded w-1/3 mb-4"></div>
              <div className="space-y-3">
                {[1, 2, 3, 4].map(j => (
                  <div key={j} className="h-6 bg-gray-200 dark:bg-gray-700 rounded"></div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>
    );
  }

  return (
    <ModuleResults
      moduleType="SWIFT-R"
      title={resultData.title}
      sections={resultData.sections}
      evidenceScore={resultData.evidenceScore}
      sources={resultData.sources}
      onExport={handleExport}
    />
  );
};

export default SwiftRResults;