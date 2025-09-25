import { Search } from 'lucide-react';
import { Button } from './ui/button';
import { Badge } from './ui/badge';
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from './ui/tooltip';

interface HistoryItem {
  id: string;
  title: string;
  module: 'swift-c' | 'swift-r' | 'swift-g';
  date: Date;
  status: 'draft' | 'complete' | 'exported';
  tags: string[];
}

interface HistoryManagementProps {
  isCollapsed: boolean;
  onOpenDashboard: () => void;
}

export function HistoryManagement({ isCollapsed, onOpenDashboard }: HistoryManagementProps) {

  const mockHistory: HistoryItem[] = [
    {
      id: '1',
      title: 'Hypertension Treatment Protocol Review',
      module: 'swift-c',
      date: new Date(Date.now() - 2 * 60 * 60 * 1000), // 2 hours ago
      status: 'complete',
      tags: ['cardiology', 'guidelines']
    },
    {
      id: '2',
      title: 'Chest X-Ray Analysis Guidelines',
      module: 'swift-r',
      date: new Date(Date.now() - 1 * 24 * 60 * 60 * 1000), // 1 day ago
      status: 'complete',
      tags: ['imaging', 'pulmonary']
    },
    {
      id: '3',
      title: 'Diabetes Management Updates',
      module: 'swift-g',
      date: new Date(Date.now() - 3 * 24 * 60 * 60 * 1000), // 3 days ago
      status: 'draft',
      tags: ['endocrinology', 'chronic-care']
    },
    {
      id: '4',
      title: 'Emergency Cardiac Protocols',
      module: 'swift-c',
      date: new Date(Date.now() - 7 * 24 * 60 * 60 * 1000), // 1 week ago
      status: 'exported',
      tags: ['emergency', 'cardiology']
    }
  ];



  if (isCollapsed) {
    return (
      <TooltipProvider>
        <Tooltip>
          <TooltipTrigger asChild>
            <Button
              variant="ghost"
              size="sm"
              onClick={onOpenDashboard}
              className="w-full p-2 text-sidebar-foreground hover:bg-sidebar-accent"
            >
              <Search className="h-4 w-4" />
              {mockHistory.length > 0 && (
                <div className="absolute -top-1 -right-1 w-3 h-3 bg-info rounded-full text-xs" />
              )}
            </Button>
          </TooltipTrigger>
          <TooltipContent side="right" className="clinical-data">
            <p>History Dashboard ({mockHistory.length} records)</p>
          </TooltipContent>
        </Tooltip>
      </TooltipProvider>
    );
  }

  return (
    <div className="space-y-2">
      <Button
        variant="ghost"
        size="sm"
        onClick={onOpenDashboard}
        className="w-full justify-between text-sidebar-foreground hover:bg-sidebar-accent clinical-data p-3"
      >
        <div className="flex items-center space-x-2">
          <Search className="h-4 w-4" />
          <span>History Dashboard</span>
          <Badge variant="outline" className="clinical-data text-xs">
            {mockHistory.length}
          </Badge>
        </div>
      </Button>
    </div>
  );
}