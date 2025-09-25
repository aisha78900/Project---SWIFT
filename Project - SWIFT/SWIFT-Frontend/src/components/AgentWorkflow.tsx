import { useState, useEffect } from 'react';
import { Badge } from './ui/badge';
import { Progress } from './ui/progress';
import { Button } from './ui/button';
import { Brain, CheckCircle, Clock, AlertCircle, Play, Pause, Square } from 'lucide-react';

interface ProcessingStage {
  id: string;
  name: string;
  status: 'pending' | 'active' | 'completed' | 'error';
  progress: number;
  estimatedTime?: string;
}

export function AgentWorkflow() {
  const [overallProgress, setOverallProgress] = useState(51);
  const [currentStage, setCurrentStage] = useState('analysis');
  const [isProcessing, setIsProcessing] = useState(true);
  const [elapsedTime, setElapsedTime] = useState(165); // seconds (2:45)
  const [estimatedRemaining, setEstimatedRemaining] = useState(51); // seconds (0:51)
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



  useEffect(() => {
    if (!isProcessing) return;

    const interval = setInterval(() => {
      setElapsedTime(prev => prev + 1);
      setEstimatedRemaining(prev => Math.max(0, prev - 1));
      
      // Simulate progress updates
      if (Math.random() > 0.7) {
        setOverallProgress(prev => Math.min(100, prev + Math.random() * 3));
      }
    }, 1000);

    return () => clearInterval(interval);
  }, [isProcessing]);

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

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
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


    </div>
  );
}