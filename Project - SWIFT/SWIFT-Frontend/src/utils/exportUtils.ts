// Export utilities for SWIFT platform

interface ExportSection {
  title: string;
  content: string[];
}

interface ExportSource {
  title: string;
  authors: string;
  journal: string;
  year: number;
  url: string;
}

interface ExportData {
  title: string;
  moduleType: 'SWIFT-R' | 'SWIFT-C' | 'SWIFT-G';
  sections: ExportSection[];
  evidenceScore: number;
  sources: ExportSource[];
}

/**
 * Export data to CSV format
 */
export const exportToCSV = (data: ExportData): void => {
  // Create CSV content
  let csvContent = 'data:text/csv;charset=utf-8,';
  
  // Add title and module type
  csvContent += `Title,${data.title}\r\n`;
  csvContent += `Module,${data.moduleType}\r\n`;
  csvContent += `Evidence Score,${data.evidenceScore}\r\n\r\n`;
  
  // Add sections
  data.sections.forEach(section => {
    csvContent += `${section.title}\r\n`;
    section.content.forEach(item => {
      csvContent += `,"${item.replace(/"/g, '""')}"\r\n`;
    });
    csvContent += '\r\n';
  });
  
  // Add sources
  csvContent += 'Sources\r\n';
  data.sources.forEach(source => {
    csvContent += `,"${source.title}","${source.authors}","${source.journal}","${source.year}","${source.url}"\r\n`;
  });
  
  // Create download link
  const encodedUri = encodeURI(csvContent);
  const link = document.createElement('a');
  link.setAttribute('href', encodedUri);
  link.setAttribute('download', `${data.moduleType}_${data.title.replace(/[^a-z0-9]/gi, '_').toLowerCase()}.csv`);
  document.body.appendChild(link);
  
  // Trigger download
  link.click();
  
  // Clean up
  document.body.removeChild(link);
};

/**
 * Export data to PDF format
 * Note: In a real implementation, you would use a library like jsPDF or pdfmake
 * This is a simplified version that demonstrates the concept
 */
export const exportToPDF = (data: ExportData): void => {
  // In a real implementation, you would use a PDF library
  // For this demo, we'll just show an alert
  alert(`Exporting to PDF: ${data.title} (${data.moduleType})`);
  
  // Example implementation with jsPDF would look like:
  /*
  import { jsPDF } from 'jspdf';
  
  // Create new PDF document
  const doc = new jsPDF();
  
  // Add title
  doc.setFontSize(18);
  doc.text(data.title, 20, 20);
  
  // Add module type and evidence score
  doc.setFontSize(12);
  doc.text(`Module: ${data.moduleType}`, 20, 30);
  doc.text(`Evidence Score: ${data.evidenceScore.toFixed(2)}`, 20, 40);
  
  let yPosition = 50;
  
  // Add sections
  data.sections.forEach(section => {
    // Add section title
    doc.setFontSize(14);
    doc.text(section.title, 20, yPosition);
    yPosition += 10;
    
    // Add section content
    doc.setFontSize(10);
    section.content.forEach(item => {
      // Check if we need a new page
      if (yPosition > 280) {
        doc.addPage();
        yPosition = 20;
      }
      
      // Add bullet point
      doc.text(`• ${item}`, 25, yPosition);
      yPosition += 7;
    });
    
    yPosition += 10;
  });
  
  // Add sources
  if (yPosition > 250) {
    doc.addPage();
    yPosition = 20;
  }
  
  doc.setFontSize(14);
  doc.text('Sources', 20, yPosition);
  yPosition += 10;
  
  doc.setFontSize(10);
  data.sources.forEach(source => {
    // Check if we need a new page
    if (yPosition > 280) {
      doc.addPage();
      yPosition = 20;
    }
    
    // Add source
    doc.text(`• ${source.title}`, 25, yPosition);
    yPosition += 5;
    doc.text(`  ${source.authors}, ${source.journal}, ${source.year}`, 25, yPosition);
    yPosition += 7;
  });
  
  // Save the PDF
  doc.save(`${data.moduleType}_${data.title.replace(/[^a-z0-9]/gi, '_').toLowerCase()}.pdf`);
  */
  
  // For now, we'll just log what would happen
  console.log('PDF Export would include:');
  console.log(`- Title: ${data.title}`);
  console.log(`- Module: ${data.moduleType}`);
  console.log(`- Evidence Score: ${data.evidenceScore}`);
  console.log('- Sections:');
  data.sections.forEach(section => {
    console.log(`  - ${section.title}`);
    section.content.forEach(item => {
      console.log(`    - ${item}`);
    });
  });
  console.log('- Sources:');
  data.sources.forEach(source => {
    console.log(`  - ${source.title}, ${source.authors}, ${source.journal}, ${source.year}`);
  });
};

/**
 * Main export function that handles both formats
 */
export const exportResults = (data: ExportData, format: 'pdf' | 'csv'): void => {
  if (format === 'pdf') {
    exportToPDF(data);
  } else if (format === 'csv') {
    exportToCSV(data);
  } else {
    console.error('Unsupported export format');
  }
};