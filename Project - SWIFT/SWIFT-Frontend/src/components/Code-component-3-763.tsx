import { useState } from 'react';
import { FileText, Upload, X } from 'lucide-react';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Label } from './ui/label';
import { Textarea } from './ui/textarea';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './ui/select';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogDescription } from './ui/dialog';
import { Separator } from './ui/separator';

interface NewAnalysisDialogProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
}

export function NewAnalysisDialog({ open, onOpenChange }: NewAnalysisDialogProps) {
  const [formData, setFormData] = useState({
    action: '',
    title: '',
    description: '',
    attachment: null as File | null
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    console.log('New Analysis Submitted:', formData);
    // Handle form submission logic here
    onOpenChange(false);
    // Reset form
    setFormData({
      action: '',
      title: '',
      description: '',
      attachment: null
    });
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0] || null;
    setFormData(prev => ({ ...prev, attachment: file }));
  };

  const removeAttachment = () => {
    setFormData(prev => ({ ...prev, attachment: null }));
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-[425px]">
        <DialogHeader>
          <DialogTitle>New Analysis</DialogTitle>
          <DialogDescription className="clinical-data">
            Create a new SWIFT analysis by selecting an action type and providing details.
          </DialogDescription>
        </DialogHeader>

        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Action Type Dropdown */}
          <div className="space-y-2">
            <Label htmlFor="action">Actions</Label>
            <Select 
              value={formData.action} 
              onValueChange={(value) => setFormData(prev => ({ ...prev, action: value }))}
            >
              <SelectTrigger className="clinical-data">
                <SelectValue placeholder="Select analysis type" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="clinical-analysis">Clinical Analysis</SelectItem>
                <SelectItem value="radiology-review">Radiology Review</SelectItem>
                <SelectItem value="guidelines-search">Guidelines Search</SelectItem>
              </SelectContent>
            </Select>
          </div>

          <Separator />

          {/* Title Field */}
          <div className="space-y-2">
            <Label htmlFor="title">Title</Label>
            <Input
              id="title"
              placeholder="Enter analysis title"
              value={formData.title}
              onChange={(e) => setFormData(prev => ({ ...prev, title: e.target.value }))}
              className="clinical-data"
            />
          </div>

          {/* Description Field */}
          <div className="space-y-2">
            <Label htmlFor="description">Description</Label>
            <Textarea
              id="description"
              placeholder="Provide a detailed description of the analysis requirements"
              value={formData.description}
              onChange={(e) => setFormData(prev => ({ ...prev, description: e.target.value }))}
              className="clinical-data min-h-[100px]"
              rows={4}
            />
          </div>

          {/* Attachment Field */}
          <div className="space-y-2">
            <Label htmlFor="attachment">Attachment</Label>
            {!formData.attachment ? (
              <div className="relative">
                <Input
                  id="attachment"
                  type="file"
                  onChange={handleFileChange}
                  className="clinical-data"
                  accept=".pdf,.doc,.docx,.txt,.jpg,.jpeg,.png"
                />
                <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
                  <div className="flex items-center space-x-2 text-muted-foreground">
                    <Upload className="h-4 w-4" />
                    <span className="clinical-data">Choose file to upload</span>
                  </div>
                </div>
              </div>
            ) : (
              <div className="flex items-center justify-between p-3 border border-border rounded-md bg-muted/50">
                <div className="flex items-center space-x-2">
                  <FileText className="h-4 w-4 text-muted-foreground" />
                  <span className="clinical-data truncate">{formData.attachment.name}</span>
                </div>
                <Button
                  type="button"
                  variant="ghost"
                  size="sm"
                  onClick={removeAttachment}
                  className="h-6 w-6 p-0 text-muted-foreground hover:text-destructive"
                >
                  <X className="h-3 w-3" />
                </Button>
              </div>
            )}
            <p className="text-xs text-muted-foreground clinical-data">
              Supported formats: PDF, DOC, DOCX, TXT, JPG, PNG (Max 10MB)
            </p>
          </div>

          {/* Action Buttons */}
          <div className="flex justify-end space-x-3 pt-4">
            <Button
              type="button"
              variant="outline"
              onClick={() => onOpenChange(false)}
              className="clinical-data"
            >
              Cancel
            </Button>
            <Button
              type="submit"
              disabled={!formData.action || !formData.title}
              className="clinical-data"
            >
              Create Analysis
            </Button>
          </div>
        </form>
      </DialogContent>
    </Dialog>
  );
}