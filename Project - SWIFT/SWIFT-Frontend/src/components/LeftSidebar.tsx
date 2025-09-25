import { useState } from 'react';
import { Menu, X, Moon, Sun, Plus } from 'lucide-react';
import { Button } from './ui/button';
import { Avatar, AvatarFallback } from './ui/avatar';
import { Separator } from './ui/separator';
import { ModuleNavigation } from './ModuleNavigation';
import { HistoryManagement } from './HistoryManagement';
import { NewAnalysisDialog } from './NewAnalysisDialog';

interface LeftSidebarProps {
  isCollapsed: boolean;
  onToggle: () => void;
  isDarkMode: boolean;
  onToggleDarkMode: () => void;
  onOpenDashboard: () => void;
}

export function LeftSidebar({ isCollapsed, onToggle, isDarkMode, onToggleDarkMode, onOpenDashboard }: LeftSidebarProps) {
  const [activeModule, setActiveModule] = useState('swift-c');
  const [isNewAnalysisOpen, setIsNewAnalysisOpen] = useState(false);
  return (
    <div className={`bg-sidebar border-r border-sidebar-border transition-all duration-300 flex flex-col ${isCollapsed ? 'w-16' : 'w-64'}`}>
      {/* Top Section - Logo/Brand */}
      <div className="p-4 border-b border-sidebar-border">
        <div className="flex items-center justify-between">
          {!isCollapsed && (
            <h1 className="text-sidebar-foreground">SWIFT</h1>
          )}
          <Button
            variant="ghost"
            size="sm"
            onClick={onToggle}
            className="text-sidebar-foreground hover:bg-sidebar-accent h-8 w-8 p-0"
          >
            {isCollapsed ? <Menu className="h-4 w-4" /> : <X className="h-4 w-4" />}
          </Button>
        </div>
      </div>

      {/* Middle Section - Primary Navigation */}
      <div className="flex-1 p-4 space-y-6">
        {/* New Analysis Button */}
        <div className="space-y-1">
          <Button
            onClick={() => setIsNewAnalysisOpen(true)}
            className="w-full justify-start bg-sidebar-primary text-sidebar-primary-foreground hover:bg-sidebar-primary/90"
          >
            <Plus className="h-4 w-4 mr-3" />
            {!isCollapsed && "New Analysis"}
          </Button>
        </div>

        <Separator className="my-4" />

        {/* Module Navigation */}
        <ModuleNavigation
          isCollapsed={isCollapsed}
          activeModule={activeModule}
          onModuleSelect={setActiveModule}
          onOpenDashboard={onOpenDashboard}
        />
        
        {/* History Management */}
        <HistoryManagement isCollapsed={isCollapsed} onOpenDashboard={onOpenDashboard} />
        
        {/* Theme Toggle Section */}
        {!isCollapsed && (
          <>
            <Separator className="my-4" />
            <div className="space-y-1">
              <Button
                variant="ghost"
                size="sm"
                onClick={onToggleDarkMode}
                className="w-full justify-start text-sidebar-foreground hover:bg-sidebar-accent clinical-data"
              >
                {isDarkMode ? <Sun className="h-4 w-4 mr-3" /> : <Moon className="h-4 w-4 mr-3" />}
                {isDarkMode ? 'Light Mode' : 'Dark Mode'}
              </Button>
            </div>
          </>
        )}
        
        {isCollapsed && (
          <>
            <div className="my-2">
              <Button
                variant="ghost"
                size="sm"
                onClick={onToggleDarkMode}
                className="w-full p-2 text-sidebar-foreground hover:bg-sidebar-accent"
              >
                {isDarkMode ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
              </Button>
            </div>
          </>
        )}
      </div>

      {/* Bottom Section - User Profile */}
      <div className="p-4 border-t border-sidebar-border">
        <div className="flex items-center space-x-3">
          <Avatar className="h-8 w-8">
            <AvatarFallback className="bg-sidebar-accent text-sidebar-foreground">A</AvatarFallback>
          </Avatar>
          {!isCollapsed && (
            <div className="flex flex-col min-w-0">
              <span className="text-sidebar-foreground patient-identifier truncate">Ahmed</span>
              <span className="text-muted-foreground clinical-data truncate">Ahmed@example.com</span>
            </div>
          )}
        </div>
      </div>

      {/* New Analysis Dialog */}
      <NewAnalysisDialog
        open={isNewAnalysisOpen}
        onOpenChange={setIsNewAnalysisOpen}
      />
    </div>
  );
}