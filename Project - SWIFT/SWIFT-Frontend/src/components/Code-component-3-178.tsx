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
  patient: {
    name: string;
    mrn: string;
  };
  procedure: {
    name: string;
    code: string;
  };
  module: 'swift-c' | 'swift-r' | 'swift-g';
  status: 'pending' | 'active' | 'approved' | 'denied' | 'draft' | 'complete';
  priority: 'routine' | 'urgent' | 'critical';
  submittedDate: Date;
  dueDate: Date;
  assignedTo: string;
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

  // Mock data similar to the Prior Authorization Dashboard
  const mockRecords: HistoryRecord[] = [
    {
      id: '1',
      patient: { name: 'Sarah Johnson', mrn: 'MRN001234' },
      procedure: { name: 'Arthroscopic Knee Surgery', code: 'PA-2024-001' },
      module: 'swift-c',
      status: 'pending',
      priority: 'routine',
      submittedDate: new Date('2024-03-14'),
      dueDate: new Date('2024-03-21'),
      assignedTo: 'Dr. Smith',
      tags: ['orthopedic', 'surgery']
    },
    {
      id: '2',
      patient: { name: 'Michael Chen', mrn: 'MRN001255' },
      procedure: { name: 'Cardiac Catheterization', code: 'PA-2024-002' },
      module: 'swift-c',
      status: 'active',
      priority: 'urgent',
      submittedDate: new Date('2024-03-13'),
      dueDate: new Date('2024-03-20'),
      assignedTo: 'Dr. Jones',
      tags: ['cardiology', 'diagnostic']
    },
    {
      id: '3',
      patient: { name: 'Emily Davis', mrn: 'MRN001236' },
      procedure: { name: 'MRI Brain with Contrast', code: 'PA-2024-003' },
      module: 'swift-r',
      status: 'approved',
      priority: 'routine',
      submittedDate: new Date('2024-03-09'),
      dueDate: new Date('2024-03-16'),
      assignedTo: 'Dr. Wilson',
      tags: ['neurology', 'imaging']
    },
    {
      id: '4',
      patient: { name: 'Robert Martinez', mrn: 'MRN001237' },
      procedure: { name: 'Physical Therapy - 12 sessions', code: 'PA-2024-004' },
      module: 'swift-g',
      status: 'denied',
      priority: 'routine',
      submittedDate: new Date('2024-03-07'),
      dueDate: new Date('2024-03-14'),
      assignedTo: 'Dr. Brown',
      tags: ['rehabilitation', 'therapy']
    },
    {
      id: '5',
      patient: { name: 'Lisa Anderson', mrn: 'MRN001238' },
      procedure: { name: 'Oncology Consultation', code: 'PA-2024-005' },
      module: 'swift-c',
      status: 'pending',
      priority: 'critical',
      submittedDate: new Date('2024-03-15'),
      dueDate: new Date('2024-03-18'),
      assignedTo: 'Dr. White',
      tags: ['oncology', 'consultation']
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

  const getDaysOverdue = (dueDate: Date) => {
    const today = new Date();
    const timeDiff = today.getTime() - dueDate.getTime();
    const daysDiff = Math.ceil(timeDiff / (1000 * 3600 * 24));
    return daysDiff > 0 ? daysDiff : 0;
  };

  const filteredRecords = mockRecords.filter(record => {
    const matchesSearch = 
      record.patient.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      record.patient.mrn.toLowerCase().includes(searchQuery.toLowerCase()) ||
      record.procedure.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      record.procedure.code.toLowerCase().includes(searchQuery.toLowerCase());
    
    const matchesStatus = statusFilter === 'all' || record.status === statusFilter;
    const matchesModule = moduleFilter === 'all' || record.module === moduleFilter;
    const matchesPriority = priorityFilter === 'all' || record.priority === priorityFilter;
    const matchesAssigned = assignedToFilter === 'all' || record.assignedTo === assignedToFilter;
    
    return matchesSearch && matchesStatus && matchesModule && matchesPriority && matchesAssigned;
  });

  const getStatusCounts = () => {
    return {
      all: mockRecords.length,
      active: mockRecords.filter(r => r.status === 'active').length,
      pending: mockRecords.filter(r => r.status === 'pending').length,
      approved: mockRecords.filter(r => r.status === 'approved').length,
      denied: mockRecords.filter(r => r.status === 'denied').length,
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
              <h1 className="text-2xl font-medium">SWIFT Clinical Dashboard</h1>
              <p className="text-muted-foreground clinical-data">
                Manage and track clinical analysis requests and guidelines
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
              New Request
            </Button>
          </div>
        </div>
      </div>

      {/* Status Tabs */}
      <div className="border-b border-border">
        <Tabs defaultValue="all" className="w-full">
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
              value="approved" 
              className="rounded-none border-b-2 border-transparent data-[state=active]:border-primary bg-transparent px-6 py-3"
            >
              Approved
              <Badge variant="secondary" className="ml-2 clinical-data">
                {statusCounts.approved}
              </Badge>
            </TabsTrigger>
            <TabsTrigger 
              value="denied" 
              className="rounded-none border-b-2 border-transparent data-[state=active]:border-primary bg-transparent px-6 py-3"
            >
              Denied
              <Badge variant="secondary" className="ml-2 clinical-data">
                {statusCounts.denied}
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
              placeholder="Search by patient name, MRN, or procedure..."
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
              <SelectItem value="approved">Approved</SelectItem>
              <SelectItem value="denied">Denied</SelectItem>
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
              <SelectValue placeholder="Assigned To" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Assignees</SelectItem>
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
                  <TableHead className="clinical-data font-medium">Patient</TableHead>
                  <TableHead className="clinical-data font-medium">Procedure</TableHead>
                  <TableHead className="clinical-data font-medium">Module</TableHead>
                  <TableHead className="clinical-data font-medium">Status</TableHead>
                  <TableHead className="clinical-data font-medium">Priority</TableHead>
                  <TableHead className="clinical-data font-medium">Submitted</TableHead>
                  <TableHead className="clinical-data font-medium">Due Date</TableHead>
                  <TableHead className="clinical-data font-medium">Assigned To</TableHead>
                  <TableHead className="clinical-data font-medium w-20">Actions</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {filteredRecords.map((record) => {
                  const moduleBadge = getModuleBadge(record.module);
                  const statusBadge = getStatusBadge(record.status);
                  const priorityBadge = getPriorityBadge(record.priority);
                  const daysOverdue = getDaysOverdue(record.dueDate);
                  
                  return (
                    <TableRow 
                      key={record.id} 
                      className="hover:bg-muted/50 cursor-pointer border-b"
                      onClick={() => handleRowClick(record.id)}
                    >
                      <TableCell className="clinical-data">
                        <div className="flex items-center space-x-3">
                          <div className="w-8 h-8 bg-muted rounded-full flex items-center justify-center">
                            <User className="h-4 w-4 text-muted-foreground" />
                          </div>
                          <div>
                            <div className="patient-identifier">{record.patient.name}</div>
                            <div className="clinical-data text-muted-foreground">{record.patient.mrn}</div>
                          </div>
                        </div>
                      </TableCell>
                      <TableCell className="clinical-data">
                        <div>
                          <div className="font-medium">{record.procedure.name}</div>
                          <div className="text-muted-foreground">{record.procedure.code}</div>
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
                        {formatDate(record.submittedDate)}
                      </TableCell>
                      <TableCell className="clinical-data">
                        <div className="flex flex-col">
                          <span className={daysOverdue > 0 ? 'text-critical font-medium' : 'text-muted-foreground'}>
                            {formatDate(record.dueDate)}
                          </span>
                          {daysOverdue > 0 && (
                            <span className="text-critical clinical-data">
                              {daysOverdue} days overdue
                            </span>
                          )}
                        </div>
                      </TableCell>
                      <TableCell className="clinical-data text-muted-foreground">
                        {record.assignedTo}
                      </TableCell>
                      <TableCell>
                        <div className="flex items-center space-x-1">
                          <Tooltip>
                            <TooltipTrigger asChild>
                              <Button variant="ghost" size="sm" className="h-8 w-8 p-0">
                                <Eye className="h-4 w-4" />
                              </Button>
                            </TooltipTrigger>
                            <TooltipContent>
                              <p>View details</p>
                            </TooltipContent>
                          </Tooltip>

                          <Tooltip>
                            <TooltipTrigger asChild>
                              <Button variant="ghost" size="sm" className="h-8 w-8 p-0">
                                <Edit className="h-4 w-4" />
                              </Button>
                            </TooltipTrigger>
                            <TooltipContent>
                              <p>Edit</p>
                            </TooltipContent>
                          </Tooltip>

                          <DropdownMenu>
                            <DropdownMenuTrigger asChild>
                              <Button variant="ghost" size="sm" className="h-8 w-8 p-0">
                                <MoreHorizontal className="h-4 w-4" />
                              </Button>
                            </DropdownMenuTrigger>
                            <DropdownMenuContent align="end">
                              <DropdownMenuItem>
                                <Download className="h-4 w-4 mr-2" />
                                Export
                              </DropdownMenuItem>
                              <DropdownMenuItem>
                                <FileText className="h-4 w-4 mr-2" />
                                Generate Report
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
                <h3 className="text-lg font-medium text-muted-foreground mb-2">No records found</h3>
                <p className="text-muted-foreground clinical-data">
                  Try adjusting your search criteria or filters
                </p>
              </div>
            )}
          </TooltipProvider>
        </ScrollArea>
      </div>
    </div>
  );
}