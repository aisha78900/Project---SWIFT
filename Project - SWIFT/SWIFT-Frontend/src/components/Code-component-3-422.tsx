import { useState } from 'react';
import { Search, Command, Save, Share, Settings, MoreHorizontal } from 'lucide-react';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Badge } from './ui/badge';
import { Breadcrumb, BreadcrumbItem, BreadcrumbLink, BreadcrumbList, BreadcrumbPage, BreadcrumbSeparator } from './ui/breadcrumb';
import { CommandDialog, CommandEmpty, CommandGroup, CommandInput, CommandItem, CommandList } from './ui/command';
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger } from './ui/dropdown-menu';

interface ContextHeaderProps {
  currentModule: string;
  currentArticle?: string;
  saveStatus: 'saved' | 'saving' | 'unsaved';
  onSave: () => void;
  onShare: () => void;
}

export function ContextHeader({ 
  currentModule, 
  currentArticle, 
  saveStatus, 
  onSave, 
  onShare 
}: ContextHeaderProps) {
  const [commandOpen, setCommandOpen] = useState(false);

  const moduleNames = {
    'swift-c': 'Clinical',
    'swift-r': 'Radiology', 
    'swift-g': 'Guidelines'
  };

  const getSaveStatusBadge = () => {
    switch (saveStatus) {
      case 'saving':
        return (
          <Badge variant="outline" className="bg-warning/10 text-warning border-warning/20 clinical-data">
            Saving...
          </Badge>
        );
      case 'unsaved':
        return (
          <Badge variant="outline" className="bg-caution/10 text-caution border-caution/20 clinical-data">
            Unsaved
          </Badge>
        );
      default:
        return (
          <Badge variant="outline" className="bg-normal/10 text-normal border-normal/20 clinical-data">
            Saved
          </Badge>
        );
    }
  };

  // Mock command items for the command palette
  const commandItems = [
    { id: 'new-clinical', label: 'New Clinical Analysis', group: 'Actions' },
    { id: 'new-radiology', label: 'New Radiology Review', group: 'Actions' },
    { id: 'new-guidelines', label: 'New Guidelines Search', group: 'Actions' },
    { id: 'export-pdf', label: 'Export as PDF', group: 'Export' },
    { id: 'export-docx', label: 'Export as DOCX', group: 'Export' },
    { id: 'search-history', label: 'Search History', group: 'Navigation' },
    { id: 'open-settings', label: 'Open Settings', group: 'Navigation' }
  ];

  return (
    <>
      <div className="h-14 bg-background/95 backdrop-blur-sm border-b border-border flex items-center justify-between px-6 sticky top-0 z-10">
        {/* Left Section - Breadcrumbs */}
        <div className="flex items-center space-x-4">
          <Breadcrumb>
            <BreadcrumbList>
              <BreadcrumbItem>
                <BreadcrumbLink href="#" className="clinical-data">
                  SWIFT
                </BreadcrumbLink>
              </BreadcrumbItem>
              <BreadcrumbSeparator />
              <BreadcrumbItem>
                <BreadcrumbLink href="#" className="clinical-data">
                  {moduleNames[currentModule as keyof typeof moduleNames] || 'Dashboard'}
                </BreadcrumbLink>
              </BreadcrumbItem>
              {currentArticle && (
                <>
                  <BreadcrumbSeparator />
                  <BreadcrumbItem>
                    <BreadcrumbPage className="clinical-data max-w-48 truncate">
                      {currentArticle}
                    </BreadcrumbPage>
                  </BreadcrumbItem>
                </>
              )}
            </BreadcrumbList>
          </Breadcrumb>
        </div>

        {/* Center Section - Quick Search */}
        <div className="flex-1 max-w-md mx-4">
          <div className="relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-muted-foreground" />
            <Input
              placeholder="Search medical terms, articles..."
              className="pl-10 clinical-data bg-muted/50"
              onClick={() => setCommandOpen(true)}
              readOnly
            />
            <Button
              variant="ghost"
              size="sm"
              className="absolute right-2 top-1/2 transform -translate-y-1/2 h-6 px-2 clinical-data text-muted-foreground"
              onClick={() => setCommandOpen(true)}
            >
              <Command className="h-3 w-3 mr-1" />
              ⌘K
            </Button>
          </div>
        </div>

        {/* Right Section - Actions */}
        <div className="flex items-center space-x-2">
          {getSaveStatusBadge()}
          
          <Button
            variant="outline"
            size="sm"
            onClick={onSave}
            disabled={saveStatus === 'saving'}
            className="clinical-data"
          >
            <Save className="h-4 w-4 mr-1" />
            Save
          </Button>
          
          <Button
            variant="outline"
            size="sm"
            onClick={onShare}
            className="clinical-data"
          >
            <Share className="h-4 w-4 mr-1" />
            Share
          </Button>

          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <Button variant="ghost" size="sm" className="h-8 w-8 p-0">
                <MoreHorizontal className="h-4 w-4" />
              </Button>
            </DropdownMenuTrigger>
            <DropdownMenuContent align="end">
              <DropdownMenuItem className="clinical-data">
                <Settings className="h-4 w-4 mr-2" />
                Settings
              </DropdownMenuItem>
              <DropdownMenuItem className="clinical-data">
                Export Options
              </DropdownMenuItem>
              <DropdownMenuItem className="clinical-data">
                View History
              </DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>
        </div>
      </div>

      {/* Command Palette */}
      <CommandDialog open={commandOpen} onOpenChange={setCommandOpen}>
        <CommandInput placeholder="Type a command or search..." className="clinical-data" />
        <CommandList>
          <CommandEmpty>No results found.</CommandEmpty>
          {['Actions', 'Export', 'Navigation'].map((group) => (
            <CommandGroup key={group} heading={group}>
              {commandItems
                .filter((item) => item.group === group)
                .map((item) => (
                  <CommandItem key={item.id} className="clinical-data">
                    {item.label}
                  </CommandItem>
                ))}
            </CommandGroup>
          ))}
        </CommandList>
      </CommandDialog>
    </>
  );
}