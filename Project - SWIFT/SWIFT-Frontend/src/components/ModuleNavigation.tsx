import { Button } from './ui/button';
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
  onOpenDashboard: () => void;
}

export function ModuleNavigation({ isCollapsed, activeModule, onModuleSelect, onOpenDashboard }: ModuleNavigationProps) {
  const modules: Module[] = [
    {
      id: 'swift-c',
      name: 'SWIFT-C (Clinical)',
      shortName: 'Clinical',
      icon: <Stethoscope className="h-5 w-5" />,
      color: 'text-normal',
      status: 'complete',
      description: 'Clinical decision support and patient care'
    },
    {
      id: 'swift-r',
      name: 'SWIFT-R (Radiology)',
      shortName: 'Radiology',
      icon: <Scan className="h-5 w-5" />,
      color: 'text-info',
      status: 'processing',
      description: 'Radiology analysis and imaging'
    },
    {
      id: 'swift-g',
      name: 'SWIFT-G (Guidelines)',
      shortName: 'Guidelines',
      icon: <ClipboardList className="h-5 w-5" />,
      color: 'text-inactive',
      status: 'idle',
      description: 'Clinical guidelines and protocols'
    }
  ];

  const handleModuleClick = (moduleId: string) => {
    onModuleSelect(moduleId);
    onOpenDashboard();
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
                onClick={() => handleModuleClick(module.id)}
                className={`
                  w-full justify-start text-sidebar-foreground hover:bg-sidebar-accent clinical-data
                  ${isCollapsed ? 'px-2' : 'px-3'}
                `}
              >
                <div className={`${module.color} ${!isCollapsed ? 'mr-3' : ''}`}>
                  {module.icon}
                </div>
                {!isCollapsed && (
                  <span className="flex-1 text-left truncate">{module.shortName}</span>
                )}
              </Button>
            </TooltipTrigger>
            <TooltipContent side="right" className="clinical-data">
              <div>
                <p className="font-medium">{module.name}</p>
                <p className="text-muted-foreground">{module.description}</p>
              </div>
            </TooltipContent>
          </Tooltip>
        ))}
      </div>
    </TooltipProvider>
  );
}