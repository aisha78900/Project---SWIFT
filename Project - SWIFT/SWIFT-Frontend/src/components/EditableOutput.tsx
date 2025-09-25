import { useState } from 'react';
import { Button } from './ui/button';
import { Textarea } from './ui/textarea';
import { Input } from './ui/input';
import { ScrollArea } from './ui/scroll-area';
import { Card, CardHeader, CardContent } from './ui/card';
import { Badge } from './ui/badge';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './ui/select';
import { Save, Edit3, Copy, Download, RefreshCw, CloudCheck, Check, X, ChevronDown } from 'lucide-react';
import { toast } from "sonner@2.0.3";

export function EditableOutput() {
  const [isEditing, setIsEditing] = useState(false);
  const [title, setTitle] = useState('Clinical Analysis Report');
  const [editingTitle, setEditingTitle] = useState(false);
  const [tempTitle, setTempTitle] = useState(title);
  const [currentVersion, setCurrentVersion] = useState('V3');
  
  const versions = [
    { value: 'V1', label: 'V1', content: '# Clinical Analysis Report - Version 1\n\nInitial analysis content...' },
    { value: 'V2', label: 'V2', content: '# Clinical Analysis Report - Version 2\n\nRevised analysis content...' },
    { value: 'V3', label: 'V3 [Current]', content: `# Clinical Analysis Report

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
*Report generated on ${new Date().toLocaleDateString()} using AI-assisted clinical decision support*` }
  ];
  
  const [content, setContent] = useState(() => {
    const initialVersion = versions.find(v => v.value === currentVersion);
    return initialVersion?.content || '';
  });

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

  const handleTitleEdit = () => {
    setTempTitle(title);
    setEditingTitle(true);
  };

  const handleTitleSave = () => {
    if (tempTitle.trim()) {
      setTitle(tempTitle.trim());
      setEditingTitle(false);
      toast.success("Title updated");
    } else {
      toast.error("Title cannot be empty");
    }
  };

  const handleTitleCancel = () => {
    setTempTitle(title);
    setEditingTitle(false);
  };

  const handleTitleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      handleTitleSave();
    } else if (e.key === 'Escape') {
      handleTitleCancel();
    }
  };

  const handleVersionChange = (version: string) => {
    const selectedVersion = versions.find(v => v.value === version);
    if (selectedVersion) {
      setCurrentVersion(version);
      setContent(selectedVersion.content);
      toast.success(`Switched to ${selectedVersion.label}`);
    }
  };

  const hasUnsavedChanges = content !== savedContent;

  return (
    <div className="h-full flex flex-col clinical-scroll-area">
      {/* Header */}
      <div className="flex items-center justify-between p-4 border-b border-border bg-card">
        <div className="flex items-center space-x-3">
          <div className="flex items-center space-x-2">
            <Edit3 className="h-4 w-4 text-info" />
            {editingTitle ? (
              <div className="flex items-center space-x-2">
                <Input
                  value={tempTitle}
                  onChange={(e) => setTempTitle(e.target.value)}
                  onKeyDown={handleTitleKeyPress}
                  className="h-8 text-card-foreground bg-background border-input"
                  autoFocus
                />
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={handleTitleSave}
                  className="h-6 w-6 p-0"
                >
                  <Check className="h-4 w-4 text-normal" />
                </Button>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={handleTitleCancel}
                  className="h-6 w-6 p-0"
                >
                  <X className="h-4 w-4 text-muted-foreground" />
                </Button>
              </div>
            ) : (
              <div 
                className="flex items-center space-x-2 cursor-pointer group"
                onClick={handleTitleEdit}
              >
                <h2 className="text-card-foreground">{title}</h2>
                <Edit3 className="h-3 w-3 text-muted-foreground opacity-0 group-hover:opacity-100 transition-opacity" />
              </div>
            )}
          </div>
          {hasUnsavedChanges && (
            <Badge variant="outline" className="bg-warning/10 text-warning border-warning/20">
              Unsaved changes
            </Badge>
          )}
        </div>
        
        <div className="flex items-center space-x-2">
          <div className="flex items-center space-x-1 px-2 py-1 rounded border border-border bg-muted/30">
            <CloudCheck className="h-4 w-4 text-normal" />
            <span className="clinical-data text-muted-foreground">
              {new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
            </span>
          </div>
          <Select value={currentVersion} onValueChange={handleVersionChange}>
            <SelectTrigger className="w-32 h-8 clinical-data">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              {versions.map((version) => (
                <SelectItem key={version.value} value={version.value}>
                  {version.label}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
          <Button
            variant="outline"
            size="sm"
            onClick={handleRegenerate}
            className="clinical-data"
          >
            <RefreshCw className="h-4 w-4" />
          </Button>
          <Button
            variant="outline"
            size="sm"
            onClick={handleCopy}
            className="clinical-data"
          >
            <Copy className="h-4 w-4" />
          </Button>
          <Button
            variant="outline"
            size="sm"
            onClick={handleDownload}
            className="clinical-data"
          >
            <Download className="h-4 w-4" />
          </Button>
          {isEditing ? (
            <Button
              onClick={handleSave}
              size="sm"
              className="clinical-data"
            >
              <Save className="h-4 w-4" />
            </Button>
          ) : (
            <Button
              variant="outline"
              onClick={() => setIsEditing(true)}
              size="sm"
              className="clinical-data"
            >
              <Edit3 className="h-4 w-4" />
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