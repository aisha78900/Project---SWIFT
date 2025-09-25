import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import ModuleResults from '../components/ModuleResults';

const SwiftCResults: React.FC = () => {
  const { id } = useParams<{ id?: string }>();
  const [isLoading, setIsLoading] = useState(true);
  const [resultData, setResultData] = useState<any>(null);

  useEffect(() => {
    // Simulate API call to fetch results
    setTimeout(() => {
      // Mock data for demonstration
      setResultData({
        title: "Clinical Assessment: Type 2 Diabetes Management",
        sections: [
          {
            title: "Key Clinical Findings",
            content: [
              "CRITICAL: HbA1c 8.7% indicates poor glycemic control",
              "Patient reports polyuria, polydipsia, and fatigue for 3 months",
              "Family history positive for T2DM in first-degree relatives",
              "BMI 31.4 kg/m² (Obese Class I)",
              "Blood pressure 142/88 mmHg (Stage 1 Hypertension)",
              "Fasting plasma glucose 178 mg/dL"
            ]
          },
          {
            title: "Diagnostic Assessment",
            content: [
              "Diagnosis: Type 2 Diabetes Mellitus with poor control",
              "Secondary diagnoses: Hypertension, Obesity",
              "Risk factors: Family history, sedentary lifestyle, obesity",
              "Complications screening: Negative for retinopathy, neuropathy pending",
              "IMPORTANT: Microalbuminuria present (ACR 45 mg/g) indicating early nephropathy"
            ]
          },
          {
            title: "Treatment Recommendations",
            content: [
              "CRITICAL: Initiate Metformin 500mg BID with meals, titrate to 1000mg BID over 4 weeks",
              "Lifestyle modifications: Caloric restriction, 150 min/week moderate exercise",
              "Blood pressure management: ACE inhibitor (Lisinopril 10mg daily)",
              "Blood glucose monitoring: Pre-meal and 2-hour post-meal",
              "Target HbA1c < 7.0%",
              "Diabetes self-management education referral"
            ]
          },
          {
            title: "Follow-up Plan",
            content: [
              "Follow-up appointment in 3 months with repeat HbA1c",
              "Referral to endocrinology if HbA1c > 8.0% at follow-up",
              "Annual comprehensive foot exam",
              "Annual dilated eye examination",
              "Monitor renal function and urine albumin every 6 months"
            ]
          }
        ],
        evidenceScore: 0.88,
        sources: [
          {
            title: "Standards of Medical Care in Diabetes",
            authors: "American Diabetes Association",
            journal: "Diabetes Care",
            year: 2023,
            url: "https://example.com/diabetes-care"
          },
          {
            title: "Management of Hyperglycemia in Type 2 Diabetes",
            authors: "Davies MJ, D'Alessio DA, et al.",
            journal: "Diabetes Care",
            year: 2022,
            url: "https://example.com/hyperglycemia"
          },
          {
            title: "Comprehensive Type 2 Diabetes Management Algorithm",
            authors: "Garber AJ, Handelsman Y, et al.",
            journal: "Endocrine Practice",
            year: 2023,
            url: "https://example.com/algorithm"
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
      moduleType="SWIFT-C"
      title={resultData.title}
      sections={resultData.sections}
      evidenceScore={resultData.evidenceScore}
      sources={resultData.sources}
      onExport={handleExport}
    />
  );
};

export default SwiftCResults;