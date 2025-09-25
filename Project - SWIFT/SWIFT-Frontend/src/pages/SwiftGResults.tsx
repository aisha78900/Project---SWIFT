import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import ModuleResults from '../components/ModuleResults';

const SwiftGResults: React.FC = () => {
  const { id } = useParams<{ id?: string }>();
  const [isLoading, setIsLoading] = useState(true);
  const [resultData, setResultData] = useState<any>(null);

  useEffect(() => {
    // Simulate API call to fetch results
    setTimeout(() => {
      // Mock data for demonstration
      setResultData({
        title: "Guidelines Summary: Acute Stroke Management",
        sections: [
          {
            title: "Critical Time-Sensitive Actions",
            content: [
              "CRITICAL: Administer IV alteplase within 4.5 hours of symptom onset for eligible patients",
              "CRITICAL: Perform emergent CT or MRI brain imaging within 20 minutes of arrival",
              "Perform NIH Stroke Scale assessment immediately upon arrival",
              "Establish last known well time",
              "Maintain blood pressure < 185/110 mmHg before thrombolytic therapy"
            ]
          },
          {
            title: "Diagnostic Pathway",
            content: [
              "Non-contrast CT brain as first-line imaging",
              "CT angiography for suspected large vessel occlusion",
              "MRI with diffusion-weighted imaging when diagnosis uncertain",
              "Laboratory studies: CBC, coagulation studies, electrolytes, glucose",
              "12-lead ECG and cardiac monitoring for arrhythmias"
            ]
          },
          {
            title: "Treatment Recommendations",
            content: [
              "IMPORTANT: Mechanical thrombectomy for large vessel occlusion within 24 hours of onset",
              "Antiplatelet therapy (aspirin 325mg) within 24-48 hours if no thrombolysis",
              "Blood pressure management: Target < 180/105 mmHg for 24 hours after thrombolysis",
              "Glucose management: Treat hyperglycemia > 140 mg/dL",
              "Temperature management: Treat fever > 38°C",
              "Early dysphagia screening before oral intake"
            ]
          },
          {
            title: "Secondary Prevention",
            content: [
              "High-intensity statin therapy for most ischemic stroke patients",
              "Antiplatelet therapy: Aspirin, clopidogrel, or aspirin-dipyridamole",
              "Anticoagulation for atrial fibrillation (direct oral anticoagulants preferred)",
              "Carotid revascularization for symptomatic stenosis > 70%",
              "Lifestyle modifications: smoking cessation, diet, exercise"
            ]
          }
        ],
        evidenceScore: 0.95,
        sources: [
          {
            title: "Guidelines for the Early Management of Patients With Acute Ischemic Stroke",
            authors: "American Heart Association/American Stroke Association",
            journal: "Stroke",
            year: 2023,
            url: "https://example.com/stroke-guidelines"
          },
          {
            title: "Guidelines for Management of Ischaemic Stroke and Transient Ischaemic Attack",
            authors: "European Stroke Organisation",
            journal: "European Stroke Journal",
            year: 2022,
            url: "https://example.com/eso-guidelines"
          },
          {
            title: "Canadian Stroke Best Practice Recommendations",
            authors: "Heart and Stroke Foundation of Canada",
            journal: "International Journal of Stroke",
            year: 2023,
            url: "https://example.com/canadian-stroke"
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
          
          {[1, 2, 3, 4].map(i => (
            <div key={i} className="mb-6">
              <div className="h-8 bg-gray-200 dark:bg-gray-700 rounded w-1/3 mb-4"></div>
              <div className="space-y-3">
                {[1, 2, 3, 4, 5].map(j => (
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
      moduleType="SWIFT-G"
      title={resultData.title}
      sections={resultData.sections}
      evidenceScore={resultData.evidenceScore}
      sources={resultData.sources}
      onExport={handleExport}
    />
  );
};

export default SwiftGResults;