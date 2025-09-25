import { useState } from 'react';
import { ChevronDown, ChevronRight, Search, Filter, Eye, Edit, Trash2, Download } from 'lucide-react';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './ui/select';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from './ui/table';
import { Badge } from './ui/badge';
import { ScrollArea } from './ui/scroll-area';
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from './ui/collapsible';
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
}

export function HistoryManagement({ isCollapsed }: HistoryManagementProps) {
  const [isExpanded, setIsExpanded] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [moduleFilter, setModuleFilter] = useState('all');
  const [statusFilter, setStatusFilter] = useState('all');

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

  const getModuleBadge = (module: HistoryItem['module']) => {
    const config = {
      'swift-c': { label: 'Clinical', color: 'bg-normal/10 text-normal border-normal/20' },
      'swift-r': { label: 'Radiology', color: 'bg-info/10 text-info border-info/20' },
      'swift-g': { label: 'Guidelines', color: 'bg-primary/10 text-primary border-primary/20' }
    };
    return config[module];
  };

  const getStatusBadge = (status: HistoryItem['status']) => {
    const config = {
      'draft': { label: 'Draft', color: 'bg-caution/10 text-caution border-caution/20' },
      'complete': { label: 'Complete', color: 'bg-normal/10 text-normal border-normal/20' },
      'exported': { label: 'Exported', color: 'bg-info/10 text-info border-info/20' }
    };
    return config[status];
  };

  const formatRelativeTime = (date: Date) => {
    const now = new Date();
    const diffMs = now.getTime() - date.getTime();
    const diffHours = Math.floor(diffMs / (1000 * 60 * 60));
    const diffDays = Math.floor(diffHours / 24);

    if (diffHours < 1) return 'Just now';
    if (diffHours < 24) return `${diffHours}h ago`;
    if (diffDays < 7) return `${diffDays}d ago`;
    return date.toLocaleDateString();
  };

  const filteredHistory = mockHistory.filter(item => {
    const matchesSearch = item.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
                         item.tags.some(tag => tag.toLowerCase().includes(searchQuery.toLowerCase()));
    const matchesModule = moduleFilter === 'all' || item.module === moduleFilter;
    const matchesStatus = statusFilter === 'all' || item.status === statusFilter;
    
    return matchesSearch && matchesModule && matchesStatus;
  });

  if (isCollapsed) {
    return (
      <TooltipProvider>
        <Tooltip>
          <TooltipTrigger asChild>
            <Button
              variant="ghost"
              size="sm"
              onClick={() => setIsExpanded(!isExpanded)}
              className="w-full p-2 text-sidebar-foreground hover:bg-sidebar-accent"
            >
              <Search className="h-4 w-4" />
              {mockHistory.length > 0 && (
                <div className="absolute -top-1 -right-1 w-3 h-3 bg-info rounded-full text-xs" />
              )}
            </Button>
          </TooltipTrigger>
          <TooltipContent side="right" className="clinical-data">
            <p>History ({mockHistory.length} articles)</p>
          </TooltipContent>
        </Tooltip>
      </TooltipProvider>
    );
  }

  return (
    <Collapsible open={isExpanded} onOpenChange={setIsExpanded}>
      <CollapsibleTrigger asChild>
        <Button
          variant="ghost"
          size="sm"
          className="w-full justify-between text-sidebar-foreground hover:bg-sidebar-accent clinical-data p-3"
        >
          <div className="flex items-center space-x-2">
            <Search className="h-4 w-4" />
            <span>History</span>
            <Badge variant="outline" className="clinical-data text-xs">
              {mockHistory.length}
            </Badge>
          </div>
          {isExpanded ? <ChevronDown className="h-4 w-4" /> : <ChevronRight className="h-4 w-4" />}
        </Button>
      </CollapsibleTrigger>
      
      <CollapsibleContent className="space-y-3 px-3 pb-3">
        {/* Search and Filters */}
        <div className="space-y-2">
          <div className="relative">
            <Search className="absolute left-2 top-2.5 h-4 w-4 text-muted-foreground" />
            <Input
              placeholder="Search articles..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="pl-8 clinical-data"
            />
          </div>
          
          <div className="flex space-x-2">
            <Select value={moduleFilter} onValueChange={setModuleFilter}>
              <SelectTrigger className="w-full clinical-data">
                <SelectValue placeholder="Module" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All Modules</SelectItem>
                <SelectItem value="swift-c">Clinical</SelectItem>
                <SelectItem value="swift-r">Radiology</SelectItem>
                <SelectItem value="swift-g">Guidelines</SelectItem>
              </SelectContent>
            </Select>
            
            <Select value={statusFilter} onValueChange={setStatusFilter}>
              <SelectTrigger className="w-full clinical-data">
                <SelectValue placeholder="Status" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All Status</SelectItem>
                <SelectItem value="draft">Draft</SelectItem>
                <SelectItem value="complete">Complete</SelectItem>
                <SelectItem value="exported">Exported</SelectItem>
              </SelectContent>
            </Select>
          </div>
        </div>

        {/* History Table */}
        <ScrollArea className="h-64 clinical-scroll-area">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead className="clinical-data">Title</TableHead>
                <TableHead className="clinical-data w-20">Module</TableHead>
                <TableHead className="clinical-data w-16">Date</TableHead>
                <TableHead className="clinical-data w-12">Actions</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {filteredHistory.map((item) => {
                const moduleBadge = getModuleBadge(item.module);
                const statusBadge = getStatusBadge(item.status);
                
                return (
                  <TableRow key={item.id} className="hover:bg-sidebar-accent/50 cursor-pointer">
                    <TableCell className="clinical-data">
                      <div>
                        <div className="truncate max-w-40" title={item.title}>
                          {item.title}
                        </div>
                        <div className="flex items-center space-x-1 mt-1">
                          <Badge className={statusBadge.color} variant="outline">
                            {statusBadge.label}
                          </Badge>
                        </div>
                      </div>
                    </TableCell>
                    <TableCell>
                      <Badge className={moduleBadge.color} variant="outline">
                        {moduleBadge.label}
                      </Badge>
                    </TableCell>
                    <TableCell className="clinical-data text-muted-foreground">
                      {formatRelativeTime(item.date)}
                    </TableCell>
                    <TableCell>
                      <div className="flex space-x-1">
                        <TooltipProvider>
                          <Tooltip>
                            <TooltipTrigger asChild>
                              <Button variant="ghost" size="sm" className="h-6 w-6 p-0">
                                <Eye className="h-3 w-3" />
                              </Button>
                            </TooltipTrigger>
                            <TooltipContent>
                              <p>View</p>
                            </TooltipContent>
                          </Tooltip>
                        </TooltipProvider>
                        
                        <TooltipProvider>
                          <Tooltip>
                            <TooltipTrigger asChild>
                              <Button variant="ghost" size="sm" className="h-6 w-6 p-0">
                                <Edit className="h-3 w-3" />
                              </Button>
                            </TooltipTrigger>
                            <TooltipContent>
                              <p>Edit</p>
                            </TooltipContent>
                          </Tooltip>
                        </TooltipProvider>
                      </div>
                    </TableCell>
                  </TableRow>
                );
              })}
            </TableBody>
          </Table>
          
          {filteredHistory.length === 0 && (
            <div className="text-center py-4">
              <p className="clinical-data text-muted-foreground">No articles found</p>
            </div>
          )}
        </ScrollArea>
      </CollapsibleContent>
    </Collapsible>
  );
}