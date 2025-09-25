import { useState, useEffect } from 'react';
import { Card, CardHeader, CardContent } from './ui/card';
import { Badge } from './ui/badge';
import { Progress } from './ui/progress';
import { ScrollArea } from './ui/scroll-area';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/tabs';
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from './ui/collapsible';
import { Button } from './ui/button';
import { Slider } from './ui/slider';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './ui/select';
import { Bot, Brain, Search, FileText, CheckCircle, Clock, AlertCircle, ChevronDown, Copy, Play, Pause, Square } from 'lucide-react';

interface ProcessingStage {
  id: string;
  name: string;
  status: 'pending' | 'active' | 'completed' | 'error';
  progress: number;
  estimatedTime?: string;
}

interface ReasoningEntry {
  id: string;
  timestamp: Date;
  stage: string;
  type: 'info' | 'warning' | 'success' | 'error';
  content: string;
  confidence?: number;
  source?: string;
  collapsible?: boolean;
  details?: string[];
}

export function AgentWorkflow() {
  const [overallProgress, setOverallProgress] = useState(35);
  const [currentStage, setCurrentStage] = useState('analysis');
  const [isProcessing, setIsProcessing] = useState(true);
  const [processingSpeed, setProcessingSpeed] = useState([2]); // 1=fast, 2=balanced, 3=thorough
  const [confidenceThreshold, setConfidenceThreshold] = useState([0.7]);
  const [elapsedTime, setElapsedTime] = useState(127); // seconds
  const [estimatedRemaining, setEstimatedRemaining] = useState(89); // seconds
  const [tokenUsage, setTokenUsage] = useState({ used: 2847, limit: 4000 });

  const [stages, setStages] = useState<ProcessingStage[]>([
    {
      id: 'research',
      name: 'Research',
      status: 'completed',
      progress: 100,
      estimatedTime: '45s'
    },
    {
      id: 'analysis',
      name: 'Analysis', 
      status: 'active',
      progress: 65,
      estimatedTime: '32s'
    },
    {
      id: 'synthesis',
      name: 'Synthesis',
      status: 'pending',
      progress: 0,
      estimatedTime: '28s'
    },
    {
      id: 'validation',
      name: 'Validation',
      status: 'pending',
      progress: 0,
      estimatedTime: '15s'
    }
  ]);

  const [reasoningLog, setReasoningLog] = useState<ReasoningEntry[]>([
    {
      id: '1',
      timestamp: new Date(Date.now() - 120000),
      stage: 'research',
      type: 'success',
      content: 'Successfully retrieved 247 relevant studies from PubMed database',
      confidence: 0.95,
      source: 'PubMed API'
    },
    {
      id: '2',
      timestamp: new Date(Date.now() - 90000),
      stage: 'research',
      type: 'info',
      content: 'Filtering studies by impact factor and publication date (2019-2024)',
      confidence: 0.88
    },
    {
      id: '3',
      timestamp: new Date(Date.now() - 60000),
      stage: 'analysis',
      type: 'info',
      content: 'Analyzing patient demographics and clinical indicators',
      confidence: 0.82,
      collapsible: true,
      details: [
        'Age range: 45-67 years (mean: 56.3)',
        'Gender distribution: 58% female, 42% male',
        'Comorbidities: Hypertension (73%), Diabetes (42%)',
        'Previous treatments: ACE inhibitors (67%), Beta-blockers (45%)'
      ]
    },
    {
      id: '4',
      timestamp: new Date(Date.now() - 30000),
      stage: 'analysis',
      type: 'warning',
      content: 'Potential drug interaction detected - requires clinical review',
      confidence: 0.76,
      source: 'Drug Interaction Database'
    },
    {
      id: '5',
      timestamp: new Date(Date.now() - 5000),
      stage: 'analysis',
      type: 'info',
      content: 'Cross-referencing findings with current clinical guidelines...',
      confidence: 0.91
    }
  ]);

  useEffect(() => {
    if (!isProcessing) return;

    const interval = setInterval(() => {
      setElapsedTime(prev => prev + 1);
      setEstimatedRemaining(prev => Math.max(0, prev - 1));
      
      // Simulate progress updates
      if (Math.random() > 0.7) {
        setOverallProgress(prev => Math.min(100, prev + Math.random() * 3));
        
        // Add new reasoning entries occasionally
        if (Math.random() > 0.9) {
          const newEntry: ReasoningEntry = {
            id: Date.now().toString(),
            timestamp: new Date(),
            stage: currentStage,
            type: 'info',
            content: 'Processing additional clinical parameters...',
            confidence: 0.7 + Math.random() * 0.3
          };
          setReasoningLog(prev => [...prev, newEntry]);
        }
      }
    }, 1000);

    return () => clearInterval(interval);
  }, [isProcessing, currentStage]);

  const getStageIcon = (status: ProcessingStage['status']) => {
    switch (status) {
      case 'active':
        return <Clock className="h-4 w-4 text-warning animate-spin" />;
      case 'completed':
        return <CheckCircle className="h-4 w-4 text-normal" />;
      case 'error':
        return <AlertCircle className="h-4 w-4 text-critical" />;
      default:
        return <div className="h-4 w-4 rounded-full border-2 border-muted-foreground" />;
    }
  };

  const getReasoningTypeColor = (type: ReasoningEntry['type']) => {
    switch (type) {
      case 'warning':
        return 'text-warning';
      case 'success':
        return 'text-normal';
      case 'error':
        return 'text-critical';
      default:
        return 'text-info';
    }
  };

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  const formatTimestamp = (date: Date) => {
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
  };

  const handlePauseResume = () => {
    setIsProcessing(!isProcessing);
  };

  const handleStop = () => {
    setIsProcessing(false);
    setOverallProgress(0);
  };

  return (
    <div className="h-full flex flex-col clinical-scroll-area">
      {/* Main Progress Header */}
      <div className="p-4 border-b border-border bg-card">
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center space-x-2">
            <Brain className="h-5 w-5 text-info" />
            <h2 className="text-card-foreground">Unified Agent Processing</h2>
          </div>
          <div className="flex items-center space-x-2">
            <Button
              variant="outline"
              size="sm"
              onClick={handlePauseResume}
              className="clinical-data"
            >
              {isProcessing ? <Pause className="h-4 w-4 mr-1" /> : <Play className="h-4 w-4 mr-1" />}
              {isProcessing ? 'Pause' : 'Resume'}
            </Button>
            <Button
              variant="outline"
              size="sm"
              onClick={handleStop}
              className="clinical-data"
            >
              <Square className="h-4 w-4 mr-1" />
              Stop
            </Button>
          </div>
        </div>

        {/* Progress and Stats */}
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <Badge className="bg-info/10 text-info border-info/20">
                {isProcessing ? 'Processing' : 'Paused'}
              </Badge>
              <span className="clinical-data text-muted-foreground">
                Stage: {currentStage}
              </span>
            </div>
            <div className="flex items-center space-x-4 clinical-data text-muted-foreground">
              <span>Elapsed: {formatTime(elapsedTime)}</span>
              <span>Remaining: {formatTime(estimatedRemaining)}</span>
            </div>
          </div>
          
          <div className="space-y-2">
            <div className="flex items-center justify-between">
              <span className="clinical-data">Overall Progress</span>
              <span className="clinical-data">{Math.round(overallProgress)}%</span>
            </div>
            <Progress value={overallProgress} className="h-2" />
          </div>

          {/* Stage Indicators */}
          <div className="flex items-center space-x-4">
            {stages.map((stage, index) => (
              <div key={stage.id} className="flex items-center space-x-2">
                {getStageIcon(stage.status)}
                <span className={`clinical-data ${stage.status === 'active' ? 'text-warning' : stage.status === 'completed' ? 'text-normal' : 'text-muted-foreground'}`}>
                  {stage.name}
                </span>
                {index < stages.length - 1 && (
                  <div className="w-8 h-px bg-border" />
                )}
              </div>
            ))}
          </div>

          {/* Token Usage */}
          <div className="flex items-center justify-between">
            <span className="clinical-data text-muted-foreground">Token Usage</span>
            <div className="flex items-center space-x-2">
              <Progress value={(tokenUsage.used / tokenUsage.limit) * 100} className="w-24 h-1" />
              <span className="clinical-data text-muted-foreground">
                {tokenUsage.used}/{tokenUsage.limit}
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Tabbed Reasoning Display */}
      <div className="flex-1 p-4">
        <Tabs defaultValue="current" className="h-full flex flex-col">
          <TabsList className="grid w-full grid-cols-5">
            <TabsTrigger value="current" className="clinical-data">Current</TabsTrigger>
            <TabsTrigger value="research" className="clinical-data">Research</TabsTrigger>
            <TabsTrigger value="synthesis" className="clinical-data">Synthesis</TabsTrigger>
            <TabsTrigger value="validation" className="clinical-data">Validation</TabsTrigger>
            <TabsTrigger value="history" className="clinical-data">History</TabsTrigger>
          </TabsList>
          
          <TabsContent value="current" className="flex-1 mt-4">
            <ScrollArea className="h-full">
              <div className="space-y-3">
                {reasoningLog
                  .filter(entry => entry.stage === currentStage)
                  .map((entry) => (
                    <Card key={entry.id} className="border-border">
                      <CardContent className="p-4">
                        <div className="flex items-start justify-between mb-2">
                          <div className="flex items-center space-x-2">
                            <div className={`w-2 h-2 rounded-full ${
                              entry.type === 'warning' ? 'bg-warning' :
                              entry.type === 'success' ? 'bg-normal' :
                              entry.type === 'error' ? 'bg-critical' : 'bg-info'
                            }`} />
                            <span className="clinical-data text-muted-foreground">
                              {formatTimestamp(entry.timestamp)}
                            </span>
                            {entry.confidence && (
                              <Badge variant="outline" className="clinical-data text-xs">
                                {Math.round(entry.confidence * 100)}%
                              </Badge>
                            )}
                          </div>
                          <Button variant="ghost" size="sm" className="h-6 w-6 p-0">
                            <Copy className="h-3 w-3" />
                          </Button>
                        </div>
                        
                        <p className={`clinical-data ${getReasoningTypeColor(entry.type)}`}>
                          {entry.content}
                        </p>
                        
                        {entry.source && (
                          <p className="clinical-data text-muted-foreground text-xs mt-1">
                            Source: {entry.source}
                          </p>
                        )}
                        
                        {entry.collapsible && entry.details && (
                          <Collapsible className="mt-2">
                            <CollapsibleTrigger asChild>
                              <Button variant="ghost" size="sm" className="p-0 h-auto clinical-data text-info">
                                <ChevronDown className="h-4 w-4 mr-1" />
                                View Details
                              </Button>
                            </CollapsibleTrigger>
                            <CollapsibleContent className="mt-2">
                              <div className="pl-4 border-l-2 border-info/20">
                                {entry.details.map((detail, index) => (
                                  <p key={index} className="clinical-data text-muted-foreground text-sm">
                                    • {detail}
                                  </p>
                                ))}
                              </div>
                            </CollapsibleContent>
                          </Collapsible>
                        )}
                      </CardContent>
                    </Card>
                  ))}
              </div>
            </ScrollArea>
          </TabsContent>
          
          <TabsContent value="research" className="flex-1 mt-4">
            <ScrollArea className="h-full">
              <div className="space-y-3">
                {reasoningLog
                  .filter(entry => entry.stage === 'research')
                  .map((entry) => (
                    <Card key={entry.id} className="border-border">
                      <CardContent className="p-4">
                        <div className="flex items-start justify-between mb-2">
                          <span className="clinical-data text-muted-foreground">
                            {formatTimestamp(entry.timestamp)}
                          </span>
                          {entry.confidence && (
                            <Badge variant="outline" className="clinical-data text-xs">
                              {Math.round(entry.confidence * 100)}%
                            </Badge>
                          )}
                        </div>
                        <p className={`clinical-data ${getReasoningTypeColor(entry.type)}`}>
                          {entry.content}
                        </p>
                        {entry.source && (
                          <p className="clinical-data text-muted-foreground text-xs mt-1">
                            Source: {entry.source}
                          </p>
                        )}
                      </CardContent>
                    </Card>
                  ))}
              </div>
            </ScrollArea>
          </TabsContent>
          
          <TabsContent value="synthesis" className="flex-1 mt-4">
            <div className="text-center py-8">
              <p className="clinical-data text-muted-foreground">Synthesis stage pending...</p>
            </div>
          </TabsContent>
          
          <TabsContent value="validation" className="flex-1 mt-4">
            <div className="text-center py-8">
              <p className="clinical-data text-muted-foreground">Validation stage pending...</p>
            </div>
          </TabsContent>
          
          <TabsContent value="history" className="flex-1 mt-4">
            <ScrollArea className="h-full">
              <div className="space-y-3">
                {reasoningLog.map((entry) => (
                  <Card key={entry.id} className="border-border">
                    <CardContent className="p-4">
                      <div className="flex items-start justify-between mb-2">
                        <div className="flex items-center space-x-2">
                          <Badge variant="outline" className="clinical-data text-xs">
                            {entry.stage}
                          </Badge>
                          <span className="clinical-data text-muted-foreground">
                            {formatTimestamp(entry.timestamp)}
                          </span>
                        </div>
                        {entry.confidence && (
                          <Badge variant="outline" className="clinical-data text-xs">
                            {Math.round(entry.confidence * 100)}%
                          </Badge>
                        )}
                      </div>
                      <p className={`clinical-data ${getReasoningTypeColor(entry.type)}`}>
                        {entry.content}
                      </p>
                    </CardContent>
                  </Card>
                ))}
              </div>
            </ScrollArea>
          </TabsContent>
        </Tabs>
      </div>

      {/* Interactive Controls Panel */}
      <div className="p-4 border-t border-border bg-muted/30">
        <div className="grid grid-cols-3 gap-4">
          <div>
            <label className="clinical-data text-muted-foreground mb-2 block">Processing Speed</label>
            <Select value={processingSpeed[0].toString()} onValueChange={(value) => setProcessingSpeed([parseInt(value)])}>
              <SelectTrigger className="clinical-data">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="1">Fast</SelectItem>
                <SelectItem value="2">Balanced</SelectItem>
                <SelectItem value="3">Thorough</SelectItem>
              </SelectContent>
            </Select>
          </div>
          
          <div>
            <label className="clinical-data text-muted-foreground mb-2 block">
              Confidence Threshold: {Math.round(confidenceThreshold[0] * 100)}%
            </label>
            <Slider
              value={confidenceThreshold}
              onValueChange={setConfidenceThreshold}
              max={1}
              min={0.1}
              step={0.05}
              className="mt-2"
            />
          </div>
          
          <div className="flex items-end">
            <Button variant="outline" className="w-full clinical-data">
              Export Reasoning
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
}