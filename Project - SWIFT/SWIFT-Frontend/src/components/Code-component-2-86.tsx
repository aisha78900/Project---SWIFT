import { useState } from 'react';
import { Button } from './ui/button';
import { Badge } from './ui/badge';
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from './ui/tooltip';
import { Stethoscope, Scan, ClipboardList } from 'lucide-react';

interface Module {
  id: string;
  name: string;
  shortName: string;
  icon: React.ReactNode;
  color: string;
  status: 'idle' | 'processing' | 'complete';
  description: string;
}

interface ModuleNavigationProps {
  isCollapsed: boolean;
  activeModule: string;
  onModuleSelect: (moduleId: string) => void;
}

export function ModuleNavigation({ isCollapsed, activeModule, onModuleSelect }: ModuleNavigationProps) {
  const modules: Module[] = [
    {
      id: 'swift-c',
      name: 'SWIFT-C (Clinical)',
      shortName: 'Clinical',
      icon: <Stethoscope className="h-5 w-5" />,
      color: 'text-normal border-normal',
      status: 'complete',
      description: 'Clinical decision support and patient care'
    },
    {
      id: 'swift-r',
      name: 'SWIFT-R (Radiology)',
      shortName: 'Radiology',
      icon: <Scan className="h-5 w-5" />,
      color: 'text-info border-info',
      status: 'processing',
      description: 'Radiology analysis and imaging'
    },
    {
      id: 'swift-g',
      name: 'SWIFT-G (Guidelines)',
      shortName: 'Guidelines',
      icon: <ClipboardList className="h-5 w-5" />,
      color: 'text-primary border-primary',
      status: 'idle',
      description: 'Clinical guidelines and protocols'
    }
  ];

  const getStatusBadge = (status: Module['status']) => {
    switch (status) {
      case 'processing':
        return <div className="w-2 h-2 bg-warning rounded-full animate-pulse" />;
      case 'complete':
        return <div className="w-2 h-2 bg-normal rounded-full" />;
      default:
        return <div className="w-2 h-2 bg-muted-foreground rounded-full" />;
    }
  };

  return (
    <TooltipProvider>
      <div className="space-y-1">
        <div className="flex items-center justify-between mb-3">
          {!isCollapsed && (
            <h3 className="text-sidebar-foreground clinical-data opacity-70">Modules</h3>
          )}
        </div>
        
        {modules.map((module) => (
          <Tooltip key={module.id}>
            <TooltipTrigger asChild>
              <Button
                variant="ghost"
                size="sm"
                onClick={() => onModuleSelect(module.id)}
                className={`
                  w-full justify-start text-sidebar-foreground hover:bg-sidebar-accent clinical-data
                  ${activeModule === module.id ? 'bg-sidebar-accent border-l-3 border-l-primary' : ''}
                  ${isCollapsed ? 'px-2' : 'px-3'}
                `}
              >
                <div className={`${module.color} ${!isCollapsed ? 'mr-3' : ''}`}>
                  {module.icon}
                </div>
                {!isCollapsed && (
                  <>
                    <span className="flex-1 text-left truncate">{module.shortName}</span>
                    <div className="flex items-center space-x-2">
                      {getStatusBadge(module.status)}
                      {module.status === 'processing' && (
                        <Badge variant="outline" className="bg-warning/10 text-warning border-warning/20 clinical-data text-xs">
                          Active
                        </Badge>
                      )}
                    </div>
                  </>
                )}
                {isCollapsed && (
                  <div className="absolute right-2">
                    {getStatusBadge(module.status)}
                  </div>
                )}
              </Button>
            </TooltipTrigger>
            <TooltipContent side="right" className="clinical-data">
              <div>
                <p className="font-medium">{module.name}</p>
                <p className="text-muted-foreground">{module.description}</p>
                <p className="text-xs text-muted-foreground mt-1">
                  Status: {module.status}
                </p>
              </div>
            </TooltipContent>
          </Tooltip>
        ))}
      </div>
    </TooltipProvider>
  );
}