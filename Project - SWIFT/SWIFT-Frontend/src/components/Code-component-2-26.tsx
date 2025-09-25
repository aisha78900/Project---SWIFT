import { useState, useEffect } from 'react';
import { Card, CardHeader, CardContent } from './ui/card';
import { Badge } from './ui/badge';
import { Progress } from './ui/progress';
import { ScrollArea } from './ui/scroll-area';
import { Bot, Brain, Search, FileText, CheckCircle, Clock, AlertCircle } from 'lucide-react';

interface Agent {
  id: string;
  name: string;
  status: 'idle' | 'working' | 'completed' | 'error';
  task: string;
  progress: number;
  reasoning: string[];
}

export function AgentWorkflow() {
  const [agents, setAgents] = useState<Agent[]>([
    {
      id: '1',
      name: 'Research Agent',
      status: 'working',
      task: 'Analyzing medical literature',
      progress: 65,
      reasoning: [
        'Searching PubMed database for relevant studies',
        'Found 247 potential papers matching criteria',
        'Filtering by publication date and impact factor',
        'Currently analyzing top 15 papers for evidence quality'
      ]
    },
    {
      id: '2',
      name: 'Analysis Agent',
      status: 'working',
      task: 'Processing clinical data',
      progress: 40,
      reasoning: [
        'Reviewing patient demographics and history',
        'Identifying key clinical indicators',
        'Cross-referencing with treatment protocols'
      ]
    },
    {
      id: '3',
      name: 'Documentation Agent',
      status: 'idle',
      task: 'Preparing final report',
      progress: 0,
      reasoning: ['Waiting for analysis completion']
    }
  ]);

  useEffect(() => {
    const interval = setInterval(() => {
      setAgents(prev => prev.map(agent => {
        if (agent.status === 'working' && agent.progress < 100) {
          const newProgress = Math.min(agent.progress + Math.random() * 5, 100);
          const newStatus = newProgress >= 100 ? 'completed' : 'working';
          
          let newReasoning = [...agent.reasoning];
          if (Math.random() > 0.8 && newReasoning.length < 6) {
            const reasoningOptions = [
              'Validating findings against clinical guidelines',
              'Checking for potential contraindications',
              'Reviewing latest research updates',
              'Analyzing treatment efficacy data',
              'Comparing with similar cases',
              'Generating evidence-based recommendations'
            ];
            const newStep = reasoningOptions[Math.floor(Math.random() * reasoningOptions.length)];
            if (!newReasoning.includes(newStep)) {
              newReasoning.push(newStep);
            }
          }
          
          return {
            ...agent,
            progress: newProgress,
            status: newStatus,
            reasoning: newReasoning
          };
        }
        return agent;
      }));
    }, 2000);

    return () => clearInterval(interval);
  }, []);

  const getStatusIcon = (status: Agent['status']) => {
    switch (status) {
      case 'working':
        return <Clock className="h-4 w-4 text-warning animate-spin" />;
      case 'completed':
        return <CheckCircle className="h-4 w-4 text-normal" />;
      case 'error':
        return <AlertCircle className="h-4 w-4 text-critical" />;
      default:
        return <Bot className="h-4 w-4 text-muted-foreground" />;
    }
  };

  const getStatusColor = (status: Agent['status']) => {
    switch (status) {
      case 'working':
        return 'bg-warning/10 text-warning border-warning/20';
      case 'completed':
        return 'bg-normal/10 text-normal border-normal/20';
      case 'error':
        return 'bg-critical/10 text-critical border-critical/20';
      default:
        return 'bg-muted text-muted-foreground';
    }
  };

  return (
    <div className="h-full p-4 clinical-scroll-area">
      <ScrollArea className="h-full">
        <div className="space-y-4">
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-center space-x-2">
              <Brain className="h-5 w-5 text-info" />
              <h2 className="text-card-foreground">Agent Workflow</h2>
            </div>
            <Badge variant="outline" className="clinical-data">
              {agents.filter(a => a.status === 'working').length} Active
            </Badge>
          </div>

          {agents.map((agent) => (
            <Card key={agent.id} className="border-border">
              <CardHeader className="pb-3">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    {getStatusIcon(agent.status)}
                    <h3 className="text-card-foreground patient-identifier">{agent.name}</h3>
                  </div>
                  <Badge className={getStatusColor(agent.status)}>
                    {agent.status}
                  </Badge>
                </div>
                <p className="text-muted-foreground clinical-data">{agent.task}</p>
                {agent.status === 'working' && (
                  <div className="space-y-2">
                    <Progress value={agent.progress} className="h-2" />
                    <span className="clinical-data text-muted-foreground">
                      {agent.progress.toFixed(0)}% complete
                    </span>
                  </div>
                )}
              </CardHeader>
              <CardContent>
                <div className="space-y-2">
                  <h4 className="clinical-data text-card-foreground">Reasoning:</h4>
                  <div className="space-y-1">
                    {agent.reasoning.map((step, index) => (
                      <div key={index} className="flex items-start space-x-2">
                        <div className="w-1.5 h-1.5 rounded-full bg-info mt-2 flex-shrink-0" />
                        <p className="clinical-data text-muted-foreground">{step}</p>
                      </div>
                    ))}
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      </ScrollArea>
    </div>
  );
}