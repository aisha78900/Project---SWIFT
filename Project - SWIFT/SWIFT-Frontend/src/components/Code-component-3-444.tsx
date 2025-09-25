import { ChevronLeft, ChevronRight, MessageSquare } from 'lucide-react';
import { Button } from './ui/button';
import { AIChat } from './AIChat';

interface RightSidebarProps {
  isCollapsed: boolean;
  onToggle: () => void;
}

export function RightSidebar({ isCollapsed, onToggle }: RightSidebarProps) {
  return (
    <div className={`bg-sidebar border-l border-sidebar-border transition-all duration-300 flex flex-col ${isCollapsed ? 'w-16' : 'w-80'}`}>
      {/* Header */}
      <div className="p-4 border-b border-sidebar-border">
        <div className="flex items-center justify-between">
          {!isCollapsed && (
            <div className="flex items-center space-x-2">
              <MessageSquare className="h-4 w-4 text-info" />
              <h3 className="text-sidebar-foreground">AI Assistant</h3>
            </div>
          )}
          <Button
            variant="ghost"
            size="sm"
            onClick={onToggle}
            className="text-sidebar-foreground hover:bg-sidebar-accent h-8 w-8 p-0"
          >
            {isCollapsed ? <ChevronLeft className="h-4 w-4" /> : <ChevronRight className="h-4 w-4" />}
          </Button>
        </div>
      </div>

      {/* Chat Section */}
      <div className="flex-1 flex flex-col min-h-0">
        {!isCollapsed ? (
          <AIChat />
        ) : (
          <div className="flex-1 flex items-center justify-center">
            <MessageSquare className="h-6 w-6 text-sidebar-foreground/50" />
          </div>
        )}
      </div>
    </div>
  );
}