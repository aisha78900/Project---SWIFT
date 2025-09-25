import { useState, useEffect } from 'react';
import { MoreHorizontal, Activity } from 'lucide-react';
import { Button } from './ui/button';
import { Badge } from './ui/badge';
import {
  ResizablePanelGroup,
  ResizablePanel,
  ResizableHandle,
} from './ui/resizable';
import { ContextHeader } from './ContextHeader';
import { AgentWorkflow } from './AgentWorkflow';
import { EditableOutput } from './EditableOutput';

interface MainContentProps {
  selectedRecordId?: string | null;
}

export function MainContent({ selectedRecordId }: MainContentProps) {
  const [saveStatus, setSaveStatus] = useState<'saved' | 'saving' | 'unsaved'>('saved');
  
  // When a record is selected from dashboard, handle loading it
  useEffect(() => {
    if (selectedRecordId) {
      console.log('Loading record:', selectedRecordId);
      // Here you would typically load the record data and populate the interface
      setSaveStatus('unsaved');
    }
  }, [selectedRecordId]);

  const handleSave = () => {
    setSaveStatus('saving');
    // Simulate save operation
    setTimeout(() => {
      setSaveStatus('saved');
    }, 1000);
  };

  const handleShare = () => {
    // Implement share functionality
    console.log('Share clicked');
  };

  return (
    <div className="flex-1 flex flex-col">
      {/* Context Header */}
      <ContextHeader
        currentModule="swift-c"
        currentArticle="Hypertension Treatment Protocol"
        saveStatus={saveStatus}
        onSave={handleSave}
        onShare={handleShare}
      />

      {/* Content Areas - Resizable */}
      <ResizablePanelGroup
        direction="vertical"
        className="flex-1"
      >
        {/* Agent Workflow Area */}
        <ResizablePanel defaultSize={60} minSize={30}>
          <div className="h-full bg-card border-r border-border">
            <AgentWorkflow />
          </div>
        </ResizablePanel>

        <ResizableHandle className="bg-border hover:bg-accent transition-colors h-1" />

        {/* Editable Output Area */}
        <ResizablePanel defaultSize={40} minSize={20}>
          <div className="h-full bg-card border-r border-border">
            <EditableOutput />
          </div>
        </ResizablePanel>
      </ResizablePanelGroup>
    </div>
  );
}