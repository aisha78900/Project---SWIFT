import { useState } from 'react';
import { 
  ArrowLeft, 
  Plus, 
  Search, 
  Filter, 
  Eye, 
  Edit, 
  Download, 
  MoreHorizontal,
  Calendar,
  User,
  FileText,
  Clock
} from 'lucide-react';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './ui/select';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from './ui/table';
import { Badge } from './ui/badge';
import { ScrollArea } from './ui/scroll-area';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/tabs';
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from './ui/tooltip';
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger } from './ui/dropdown-menu';

interface HistoryRecord {
  id: string;
  analysisTitle: string;
  sourceDocument: string;
  module: 'swift-c' | 'swift-r' | 'swift-g';
  status: 'pending' | 'active' | 'approved' | 'denied' | 'complete' | 'draft';
  priority: 'routine' | 'urgent' | 'critical';
  createdDate: Date;
  lastModified: Date;
  createdBy: string;
  outputLength: number;
  tags: string[];
}

interface HistoryDashboardProps {
  onClose: () => void;
  onSelectRecord: (recordId: string) => void;
}

export function HistoryDashboard({ onClose, onSelectRecord }: HistoryDashboardProps) {
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState('all');
  const [moduleFilter, setModuleFilter] = useState('all');
  const [priorityFilter, setPriorityFilter] = useState('all');
  const [assignedToFilter, setAssignedToFilter] = useState('all');

  // Mock data for SWIFT analysis history
  const mockRecords: HistoryRecord[] = [
    {
      id: '1',
      analysisTitle: 'Arthroscopic Knee Surgery Guidelines',
      sourceDocument: 'AAOS Clinical Practice Guidelines 2024',
      module: 'swift-c',
      status: 'complete',
      priority: 'routine',
      createdDate: new Date('2024-03-13'),
      lastModified: new Date('2024-03-20'),
      createdBy: 'Dr. Smith',
      outputLength: 847,
      tags: ['orthopedic', 'surgery', 'guidelines']
    },
    {
      id: '2',
      analysisTitle: 'Cardiac Catheterization Protocols',
      sourceDocument: 'AHA/ACC Cardiac Cath Guidelines',
      module: 'swift-c',
      status: 'active',
      priority: 'urgent',
      createdDate: new Date('2024-03-12'),
      lastModified: new Date('2024-03-19'),
      createdBy: 'Dr. Jones',
      outputLength: 1203,
      tags: ['cardiology', 'intervention', 'protocols']
    },
    {
      id: '3',
      analysisTitle: 'MRI Brain Contrast Indications',
      sourceDocument: 'ACR Appropriateness Criteria',
      module: 'swift-r',
      status: 'approved',
      priority: 'routine',
      createdDate: new Date('2024-03-08'),
      lastModified: new Date('2024-03-15'),
      createdBy: 'Dr. Wilson',
      outputLength: 692,
      tags: ['neurology', 'imaging', 'contrast']
    },
    {
      id: '4',
      analysisTitle: 'Physical Therapy Guidelines',
      sourceDocument: 'APTA Clinical Guidelines 2024',
      module: 'swift-g',
      status: 'draft',
      priority: 'routine',
      createdDate: new Date('2024-03-06'),
      lastModified: new Date('2024-03-13'),
      createdBy: 'Dr. Brown',
      outputLength: 435,
      tags: ['rehabilitation', 'therapy', 'guidelines']
    },
    {
      id: '5',
      analysisTitle: 'Oncology Treatment Pathways',
      sourceDocument: 'NCCN Guidelines Version 2024.1',
      module: 'swift-c',
      status: 'pending',
      priority: 'critical',
      createdDate: new Date('2024-03-14'),
      lastModified: new Date('2024-03-17'),
      createdBy: 'Dr. White',
      outputLength: 1456,
      tags: ['oncology', 'treatment', 'pathways']
    }
  ];

  const getModuleBadge = (module: HistoryRecord['module']) => {
    const config = {
      'swift-c': { label: 'Clinical', color: 'bg-normal/10 text-normal border-normal/20' },
      'swift-r': { label: 'Radiology', color: 'bg-info/10 text-info border-info/20' },
      'swift-g': { label: 'Guidelines', color: 'bg-primary/10 text-primary border-primary/20' }
    };
    return config[module];
  };

  const getStatusBadge = (status: HistoryRecord['status']) => {
    const config = {
      'pending': { label: 'Pending', color: 'bg-caution/10 text-caution border-caution/20' },
      'active': { label: 'Active', color: 'bg-info/10 text-info border-info/20' },
      'approved': { label: 'Approved', color: 'bg-normal/10 text-normal border-normal/20' },
      'denied': { label: 'Denied', color: 'bg-critical/10 text-critical border-critical/20' },
      'draft': { label: 'Draft', color: 'bg-inactive/10 text-inactive border-inactive/20' },
      'complete': { label: 'Complete', color: 'bg-normal/10 text-normal border-normal/20' }
    };
    return config[status];
  };

  const getPriorityBadge = (priority: HistoryRecord['priority']) => {
    const config = {
      'routine': { label: 'Routine', color: 'bg-muted/50 text-muted-foreground' },
      'urgent': { label: 'Urgent', color: 'bg-warning/10 text-warning border-warning/20' },
      'critical': { label: 'Critical', color: 'bg-critical/10 text-critical border-critical/20' }
    };
    return config[priority];
  };

  const formatDate = (date: Date) => {
    return date.toLocaleDateString('en-US', { 
      month: 'short', 
      day: 'numeric', 
      year: 'numeric' 
    });
  };

  const getDaysAgo = (date: Date) => {
    const today = new Date();
    const timeDiff = today.getTime() - date.getTime();
    const daysDiff = Math.ceil(timeDiff / (1000 * 3600 * 24));
    return daysDiff;
  };

  const filteredRecords = mockRecords.filter(record => {
    const matchesSearch = 
      record.analysisTitle.toLowerCase().includes(searchQuery.toLowerCase()) ||
      record.sourceDocument.toLowerCase().includes(searchQuery.toLowerCase()) ||
      record.createdBy.toLowerCase().includes(searchQuery.toLowerCase()) ||
      record.tags.some(tag => tag.toLowerCase().includes(searchQuery.toLowerCase()));
    
    const matchesStatus = statusFilter === 'all' || record.status === statusFilter;
    const matchesModule = moduleFilter === 'all' || record.module === moduleFilter;
    const matchesPriority = priorityFilter === 'all' || record.priority === priorityFilter;
    const matchesAssigned = assignedToFilter === 'all' || record.createdBy === assignedToFilter;
    
    return matchesSearch && matchesStatus && matchesModule && matchesPriority && matchesAssigned;
  });

  const getStatusCounts = () => {
    return {
      all: mockRecords.length,
      active: mockRecords.filter(r => r.status === 'active').length,
      pending: mockRecords.filter(r => r.status === 'pending').length,
      complete: mockRecords.filter(r => r.status === 'complete').length,
      draft: mockRecords.filter(r => r.status === 'draft').length,
    };
  };

  const statusCounts = getStatusCounts();

  const handleRowClick = (recordId: string) => {
    onSelectRecord(recordId);
    onClose();
  };

  return (
    <div className="h-screen w-full bg-background flex flex-col">
      {/* Header */}
      <div className="border-b border-border bg-card p-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-4">
            <Button 
              variant="outline" 
              size="sm" 
              onClick={onClose}
              className="flex items-center space-x-2"
            >
              <ArrowLeft className="h-4 w-4" />
              <span>Back to Chat</span>
            </Button>
            <div>
              <h1 className="text-2xl font-medium">SWIFT Analysis History</h1>
              <p className="text-muted-foreground clinical-data">
                Review, edit, and download your previous clinical analysis outputs
              </p>
            </div>
          </div>
          <div className="flex items-center space-x-2">
            <Button variant="outline" size="sm">
              <Plus className="h-4 w-4 mr-2" />
              New Analysis
            </Button>
            <Button variant="default" size="sm">
              <Plus className="h-4 w-4 mr-2" />
              Import Document
            </Button>
          </div>
        </div>
      </div>

      {/* Status Tabs */}
      <div className="border-b border-border">
        <Tabs defaultValue="all" className="w-full" onValueChange={setStatusFilter}>
          <TabsList className="w-full justify-start h-12 bg-transparent border-none rounded-none p-0">
            <TabsTrigger 
              value="all" 
              className="rounded-none border-b-2 border-transparent data-[state=active]:border-primary bg-transparent px-6 py-3"
            >
              All Records
              <Badge variant="secondary" className="ml-2 clinical-data">
                {statusCounts.all}
              </Badge>
            </TabsTrigger>
            <TabsTrigger 
              value="active" 
              className="rounded-none border-b-2 border-transparent data-[state=active]:border-primary bg-transparent px-6 py-3"
            >
              Active
              <Badge variant="secondary" className="ml-2 clinical-data">
                {statusCounts.active}
              </Badge>
            </TabsTrigger>
            <TabsTrigger 
              value="pending" 
              className="rounded-none border-b-2 border-transparent data-[state=active]:border-primary bg-transparent px-6 py-3"
            >
              Pending
              <Badge variant="secondary" className="ml-2 clinical-data">
                {statusCounts.pending}
              </Badge>
            </TabsTrigger>
            <TabsTrigger 
              value="complete" 
              className="rounded-none border-b-2 border-transparent data-[state=active]:border-primary bg-transparent px-6 py-3"
            >
              Complete
              <Badge variant="secondary" className="ml-2 clinical-data">
                {mockRecords.filter(r => r.status === 'complete').length}
              </Badge>
            </TabsTrigger>
            <TabsTrigger 
              value="draft" 
              className="rounded-none border-b-2 border-transparent data-[state=active]:border-primary bg-transparent px-6 py-3"
            >
              Draft
              <Badge variant="secondary" className="ml-2 clinical-data">
                {mockRecords.filter(r => r.status === 'draft').length}
              </Badge>
            </TabsTrigger>
          </TabsList>
        </Tabs>
      </div>

      {/* Search and Filters */}
      <div className="p-6 border-b border-border">
        <div className="flex items-center space-x-4">
          <div className="relative flex-1 max-w-md">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-muted-foreground" />
            <Input
              placeholder="Search by analysis title, source document, or author..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="pl-10 clinical-data"
            />
          </div>
          
          <Select value={statusFilter} onValueChange={setStatusFilter}>
            <SelectTrigger className="w-32 clinical-data">
              <SelectValue placeholder="Status" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Status</SelectItem>
              <SelectItem value="pending">Pending</SelectItem>
              <SelectItem value="active">Active</SelectItem>
              <SelectItem value="complete">Complete</SelectItem>
              <SelectItem value="draft">Draft</SelectItem>
            </SelectContent>
          </Select>

          <Select value="all" onValueChange={() => {}}>
            <SelectTrigger className="w-32 clinical-data">
              <SelectValue placeholder="Priority" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Priority</SelectItem>
              <SelectItem value="routine">Routine</SelectItem>
              <SelectItem value="urgent">Urgent</SelectItem>
              <SelectItem value="critical">Critical</SelectItem>
            </SelectContent>
          </Select>

          <Select value="all" onValueChange={() => {}}>
            <SelectTrigger className="w-40 clinical-data">
              <SelectValue placeholder="Created By" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Authors</SelectItem>
              <SelectItem value="dr-smith">Dr. Smith</SelectItem>
              <SelectItem value="dr-jones">Dr. Jones</SelectItem>
              <SelectItem value="dr-wilson">Dr. Wilson</SelectItem>
            </SelectContent>
          </Select>

          <Button variant="outline" size="sm">
            <Filter className="h-4 w-4 mr-2" />
            Filters
          </Button>
        </div>
      </div>

      {/* Table */}
      <div className="flex-1 overflow-hidden">
        <ScrollArea className="h-full clinical-documentation-scroll">
          <TooltipProvider>
            <Table>
              <TableHeader>
                <TableRow className="border-b">
                  <TableHead className="clinical-data font-medium">Analysis Title</TableHead>
                  <TableHead className="clinical-data font-medium">Source Document</TableHead>
                  <TableHead className="clinical-data font-medium">Module</TableHead>
                  <TableHead className="clinical-data font-medium">Status</TableHead>
                  <TableHead className="clinical-data font-medium">Priority</TableHead>
                  <TableHead className="clinical-data font-medium">Created</TableHead>
                  <TableHead className="clinical-data font-medium">Last Modified</TableHead>
                  <TableHead className="clinical-data font-medium">Created By</TableHead>
                  <TableHead className="clinical-data font-medium w-20">Actions</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {filteredRecords.map((record) => {
                  const moduleBadge = getModuleBadge(record.module);
                  const statusBadge = getStatusBadge(record.status);
                  const priorityBadge = getPriorityBadge(record.priority);
                  const daysAgo = getDaysAgo(record.lastModified);
                  
                  return (
                    <TableRow 
                      key={record.id} 
                      className="hover:bg-muted/50 cursor-pointer border-b"
                      onClick={() => handleRowClick(record.id)}
                    >
                      <TableCell className="clinical-data">
                        <div className="flex items-center space-x-3">
                          <div className="w-8 h-8 bg-muted rounded-full flex items-center justify-center">
                            <FileText className="h-4 w-4 text-muted-foreground" />
                          </div>
                          <div>
                            <div className="font-medium">{record.analysisTitle}</div>
                            <div className="clinical-data text-muted-foreground">{record.outputLength} words</div>
                          </div>
                        </div>
                      </TableCell>
                      <TableCell className="clinical-data">
                        <div>
                          <div className="font-medium">{record.sourceDocument}</div>
                          <div className="text-muted-foreground flex flex-wrap gap-1 mt-1">
                            {record.tags.slice(0, 2).map((tag, index) => (
                              <span key={index} className="text-xs bg-muted px-1.5 py-0.5 rounded">
                                {tag}
                              </span>
                            ))}
                          </div>
                        </div>
                      </TableCell>
                      <TableCell>
                        <Badge className={moduleBadge.color} variant="outline">
                          {moduleBadge.label}
                        </Badge>
                      </TableCell>
                      <TableCell>
                        <Badge className={statusBadge.color} variant="outline">
                          {statusBadge.label}
                        </Badge>
                      </TableCell>
                      <TableCell>
                        <Badge className={priorityBadge.color} variant="outline">
                          {priorityBadge.label}
                        </Badge>
                      </TableCell>
                      <TableCell className="clinical-data text-muted-foreground">
                        {formatDate(record.createdDate)}
                      </TableCell>
                      <TableCell className="clinical-data">
                        <div className="flex flex-col">
                          <span className="text-muted-foreground">
                            {formatDate(record.lastModified)}
                          </span>
                          <span className="text-muted-foreground clinical-data">
                            {daysAgo === 0 ? 'Today' : `${daysAgo} days ago`}
                          </span>
                        </div>
                      </TableCell>
                      <TableCell className="clinical-data text-muted-foreground">
                        {record.createdBy}
                      </TableCell>
                      <TableCell>
                        <div className="flex items-center space-x-1">
                          <Tooltip>
                            <TooltipTrigger asChild>
                              <button 
                                className="inline-flex items-center justify-center h-8 w-8 rounded-md hover:bg-accent hover:text-accent-foreground text-muted-foreground transition-colors"
                                onClick={(e) => e.stopPropagation()}
                              >
                                <Eye className="h-4 w-4" />
                              </button>
                            </TooltipTrigger>
                            <TooltipContent>
                              <p>View analysis</p>
                            </TooltipContent>
                          </Tooltip>

                          <Tooltip>
                            <TooltipTrigger asChild>
                              <button 
                                className="inline-flex items-center justify-center h-8 w-8 rounded-md hover:bg-accent hover:text-accent-foreground text-muted-foreground transition-colors"
                                onClick={(e) => e.stopPropagation()}
                              >
                                <Edit className="h-4 w-4" />
                              </button>
                            </TooltipTrigger>
                            <TooltipContent>
                              <p>Edit analysis</p>
                            </TooltipContent>
                          </Tooltip>

                          <DropdownMenu>
                            <DropdownMenuTrigger asChild>
                              <button 
                                className="inline-flex items-center justify-center h-8 w-8 rounded-md hover:bg-accent hover:text-accent-foreground text-muted-foreground transition-colors"
                                onClick={(e) => e.stopPropagation()}
                              >
                                <MoreHorizontal className="h-4 w-4" />
                              </button>
                            </DropdownMenuTrigger>
                            <DropdownMenuContent align="end">
                              <DropdownMenuItem>
                                <Download className="h-4 w-4 mr-2" />
                                Download Analysis
                              </DropdownMenuItem>
                              <DropdownMenuItem>
                                <FileText className="h-4 w-4 mr-2" />
                                Export as PDF
                              </DropdownMenuItem>
                              <DropdownMenuItem>
                                <Edit className="h-4 w-4 mr-2" />
                                Duplicate & Edit
                              </DropdownMenuItem>
                            </DropdownMenuContent>
                          </DropdownMenu>
                        </div>
                      </TableCell>
                    </TableRow>
                  );
                })}
              </TableBody>
            </Table>
            
            {filteredRecords.length === 0 && (
              <div className="text-center py-12">
                <FileText className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
                <h3 className="text-lg font-medium text-muted-foreground mb-2">No analysis records found</h3>
                <p className="text-muted-foreground clinical-data">
                  Try adjusting your search criteria or filters, or create a new analysis
                </p>
              </div>
            )}
          </TooltipProvider>
        </ScrollArea>
      </div>
    </div>
  );
}