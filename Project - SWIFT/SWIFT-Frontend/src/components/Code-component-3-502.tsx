import { useState } from 'react';
import { Button } from './ui/button';
import { Textarea } from './ui/textarea';
import { ScrollArea } from './ui/scroll-area';
import { Card, CardHeader, CardContent } from './ui/card';
import { Badge } from './ui/badge';
import { Save, Edit3, Copy, Download, RefreshCw } from 'lucide-react';
import { toast } from "sonner@2.0.3";

export function EditableOutput() {
  const [isEditing, setIsEditing] = useState(false);
  const [content, setContent] = useState(`# Clinical Analysis Report

## Patient Summary
Based on the comprehensive analysis of clinical data and current medical literature, the following recommendations are provided:

## Key Findings
- Laboratory values indicate elevated inflammatory markers
- Imaging studies show moderate progression since last assessment
- Current treatment protocol appears to be partially effective

## Recommendations
1. **Immediate Actions:**
   - Adjust current medication dosage based on recent lab results
   - Schedule follow-up imaging in 4-6 weeks
   - Consider consultation with specialist if symptoms persist

2. **Monitoring:**
   - Weekly lab monitoring for the next month
   - Patient-reported outcome measures every 2 weeks
   - Vital signs assessment at each visit

3. **Patient Education:**
   - Provide updated medication schedule
   - Review warning signs requiring immediate attention
   - Lifestyle modifications to support treatment

## Evidence Base
This analysis is supported by recent studies from high-impact journals including:
- Clinical efficacy data from 3 randomized controlled trials
- Meta-analysis of treatment protocols (n=1,247 patients)
- Updated clinical guidelines from professional associations

## Next Steps
- Implementation of revised treatment plan
- Patient follow-up scheduled for next week
- Coordination with care team members

---
*Report generated on ${new Date().toLocaleDateString()} using AI-assisted clinical decision support*`);

  const [savedContent, setSavedContent] = useState(content);
  const [lastSaved, setLastSaved] = useState(new Date());

  const handleSave = () => {
    setSavedContent(content);
    setLastSaved(new Date());
    setIsEditing(false);
    toast.success("Report saved successfully");
  };

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(content);
      toast.success("Content copied to clipboard");
    } catch (err) {
      toast.error("Failed to copy content");
    }
  };

  const handleDownload = () => {
    const blob = new Blob([content], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `clinical-report-${new Date().toISOString().split('T')[0]}.md`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    toast.success("Report downloaded");
  };

  const handleRegenerate = () => {
    toast.info("Regenerating report...");
    // This would trigger the AI agents to regenerate the content
  };

  const hasUnsavedChanges = content !== savedContent;

  return (
    <div className="h-full flex flex-col clinical-scroll-area">
      {/* Header */}
      <div className="flex items-center justify-between p-4 border-b border-border bg-card">
        <div className="flex items-center space-x-3">
          <div className="flex items-center space-x-2">
            <Edit3 className="h-4 w-4 text-info" />
            <h2 className="text-card-foreground">Final Output</h2>
          </div>
          {hasUnsavedChanges && (
            <Badge variant="outline" className="bg-warning/10 text-warning border-warning/20">
              Unsaved changes
            </Badge>
          )}
        </div>
        
        <div className="flex items-center space-x-2">
          <Button
            variant="outline"
            size="sm"
            onClick={handleRegenerate}
            className="clinical-data"
          >
            <RefreshCw className="h-4 w-4 mr-1" />
            Regenerate
          </Button>
          <Button
            variant="outline"
            size="sm"
            onClick={handleCopy}
            className="clinical-data"
          >
            <Copy className="h-4 w-4 mr-1" />
            Copy
          </Button>
          <Button
            variant="outline"
            size="sm"
            onClick={handleDownload}
            className="clinical-data"
          >
            <Download className="h-4 w-4 mr-1" />
            Download
          </Button>
          {isEditing ? (
            <Button
              onClick={handleSave}
              size="sm"
              className="clinical-data"
            >
              <Save className="h-4 w-4 mr-1" />
              Save
            </Button>
          ) : (
            <Button
              variant="outline"
              onClick={() => setIsEditing(true)}
              size="sm"
              className="clinical-data"
            >
              <Edit3 className="h-4 w-4 mr-1" />
              Edit
            </Button>
          )}
        </div>
      </div>

      {/* Content */}
      <div className="flex-1 p-4">
        {isEditing ? (
          <div className="h-full">
            <Textarea
              value={content}
              onChange={(e) => setContent(e.target.value)}
              className="h-full resize-none clinical-data font-mono"
              placeholder="Enter your content here..."
            />
          </div>
        ) : (
          <ScrollArea className="h-full">
            <Card className="border-border">
              <CardContent className="p-6">
                <pre className="whitespace-pre-wrap clinical-data text-card-foreground">
                  {content}
                </pre>
              </CardContent>
            </Card>
          </ScrollArea>
        )}
      </div>

      {/* Footer */}
      <div className="px-4 py-2 border-t border-border bg-muted/50">
        <p className="clinical-data text-muted-foreground">
          Last saved: {lastSaved.toLocaleString()}
          {hasUnsavedChanges && ' • Unsaved changes'}
        </p>
      </div>
    </div>
  );
}