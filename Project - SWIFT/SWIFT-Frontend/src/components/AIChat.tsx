import { useState, useEffect } from 'react';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { ScrollArea } from './ui/scroll-area';
import { Avatar, AvatarFallback } from './ui/avatar';
import { Send, Bot, User, Loader2, Paperclip, X, FileText, Image as ImageIcon, Mic, MicOff, StopCircle } from 'lucide-react';
import { Card, CardContent } from './ui/card';
import { Textarea } from './ui/textarea';
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from './ui/tooltip';

interface Attachment {
  id: string;
  name: string;
  type: string;
  size: number;
  url?: string;
}

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  attachments?: Attachment[];
}

export function AIChat() {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      role: 'assistant',
      content: 'Hello! I\'m your AI assistant. I can help you with clinical analysis, research questions, or provide guidance on the current workflow. How can I assist you today?',
      timestamp: new Date()
    }
  ]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [attachments, setAttachments] = useState<Attachment[]>([]);
  const [isRecording, setIsRecording] = useState(false);
  const [showAttachmentMenu, setShowAttachmentMenu] = useState(false);

  const scrollToBottom = () => {
    // Use a more reliable method to scroll to bottom
    setTimeout(() => {
      const scrollContainer = document.querySelector('#chat-scroll-area [data-radix-scroll-area-viewport]');
      if (scrollContainer) {
        scrollContainer.scrollTop = scrollContainer.scrollHeight;
      }
    }, 100);
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if ((!input.trim() && attachments.length === 0) || isLoading) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: input,
      timestamp: new Date(),
      attachments: attachments.length > 0 ? [...attachments] : undefined
    };

    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setAttachments([]);
    setIsLoading(true);

    // Simulate AI response
    setTimeout(() => {
      const responses = [
        'Based on the current analysis, I recommend focusing on the inflammatory markers. The elevated CRP levels suggest an active inflammatory process that may require immediate attention.',
        'I\'ve reviewed the agent workflow above. The Research Agent has identified several relevant studies that support the current treatment approach. Would you like me to summarize the key findings?',
        'The clinical data shows good correlation with established treatment protocols. I can help you interpret specific lab values or suggest additional monitoring parameters if needed.',
        'I notice the Documentation Agent is preparing the final report. I can assist with reviewing the recommendations or suggest additional clinical considerations based on current guidelines.',
        'The analysis appears comprehensive. However, I recommend considering patient-specific factors such as comorbidities and medication interactions. Would you like me to elaborate on any particular aspect?',
        attachments.length > 0 ? 'I\'ve reviewed the attached files. The clinical documentation shows relevant findings that support the current analysis. Let me analyze the key points from your attachments and provide targeted recommendations.' : ''
      ];

      const aiMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: responses[Math.floor(Math.random() * responses.length)],
        timestamp: new Date()
      };

      setMessages(prev => [...prev, aiMessage]);
      setIsLoading(false);
    }, 1000 + Math.random() * 2000);
  };

  const handleFileUpload = (event: React.ChangeEvent<HTMLInputElement>) => {
    const files = event.target.files;
    if (!files) return;

    Array.from(files).forEach(file => {
      const attachment: Attachment = {
        id: Date.now().toString() + Math.random(),
        name: file.name,
        type: file.type,
        size: file.size,
        url: URL.createObjectURL(file)
      };
      setAttachments(prev => [...prev, attachment]);
    });
    
    setShowAttachmentMenu(false);
  };

  const removeAttachment = (id: string) => {
    setAttachments(prev => prev.filter(att => att.id !== id));
  };

  const toggleRecording = () => {
    setIsRecording(!isRecording);
    // Implement voice recording logic here
  };

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  const getFileIcon = (type: string) => {
    if (type.startsWith('image/')) return <ImageIcon className="h-4 w-4" />;
    return <FileText className="h-4 w-4" />;
  };

  const formatTime = (date: Date) => {
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  return (
    <TooltipProvider>
      <div className="h-full flex flex-col bg-background">
        {/* Chat Messages */}
        <ScrollArea id="chat-scroll-area" className="flex-1 clinical-scroll-area">
          <div className="px-4 py-6 space-y-6">
            {messages.map((message) => (
              <div
                key={message.id}
                className={`group flex items-start gap-4 ${
                  message.role === 'user' ? 'flex-row-reverse' : ''
                }`}
              >
                <Avatar className="h-8 w-8 flex-shrink-0 ring-2 ring-border/50">
                  <AvatarFallback className={message.role === 'user' ? 'bg-primary text-primary-foreground' : 'bg-gradient-to-br from-blue-500 to-purple-600 text-white'}>
                    {message.role === 'user' ? <User className="h-4 w-4" /> : <Bot className="h-4 w-4" />}
                  </AvatarFallback>
                </Avatar>
                
                <div className={`flex-1 space-y-2 ${message.role === 'user' ? 'flex flex-col items-end' : ''}`}>
                  {/* Message Content */}
                  <div className={`max-w-[85%] ${
                    message.role === 'user' 
                      ? 'bg-primary text-primary-foreground rounded-3xl rounded-tr-lg px-4 py-3' 
                      : 'bg-muted/50 rounded-3xl rounded-tl-lg px-4 py-3 border border-border/50'
                  }`}>
                    <p className="clinical-data leading-relaxed whitespace-pre-wrap">{message.content}</p>
                    
                    {/* Attachments */}
                    {message.attachments && message.attachments.length > 0 && (
                      <div className="mt-3 space-y-2">
                        {message.attachments.map((attachment) => (
                          <div key={attachment.id} className="flex items-center gap-2 p-2 bg-background/10 rounded-lg border border-border/20">
                            {getFileIcon(attachment.type)}
                            <div className="flex-1 min-w-0">
                              <p className="clinical-data truncate">{attachment.name}</p>
                              <p className="text-xs opacity-70">{formatFileSize(attachment.size)}</p>
                            </div>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                  
                  {/* Timestamp */}
                  <div className={`flex items-center gap-2 px-2 ${message.role === 'user' ? 'justify-end' : ''}`}>
                    <span className="text-xs text-muted-foreground opacity-0 group-hover:opacity-100 transition-opacity">
                      {formatTime(message.timestamp)}
                    </span>
                  </div>
                </div>
              </div>
            ))}
            
            {/* Loading State */}
            {isLoading && (
              <div className="flex items-start gap-4">
                <Avatar className="h-8 w-8 ring-2 ring-border/50">
                  <AvatarFallback className="bg-gradient-to-br from-blue-500 to-purple-600 text-white">
                    <Bot className="h-4 w-4" />
                  </AvatarFallback>
                </Avatar>
                <div className="bg-muted/50 rounded-3xl rounded-tl-lg px-4 py-3 border border-border/50">
                  <div className="flex items-center gap-2">
                    <div className="flex gap-1">
                      <div className="w-2 h-2 bg-primary/60 rounded-full animate-bounce [animation-delay:-0.3s]"></div>
                      <div className="w-2 h-2 bg-primary/60 rounded-full animate-bounce [animation-delay:-0.15s]"></div>
                      <div className="w-2 h-2 bg-primary/60 rounded-full animate-bounce"></div>
                    </div>
                    <span className="clinical-data text-muted-foreground">AI is thinking...</span>
                  </div>
                </div>
              </div>
            )}
          </div>
        </ScrollArea>

        {/* Input Area */}
        <div className="border-t border-border bg-background/95 backdrop-blur-sm">
          {/* Attachments Preview */}
          {attachments.length > 0 && (
            <div className="px-4 pt-3 pb-2">
              <div className="flex flex-wrap gap-2">
                {attachments.map((attachment) => (
                  <div key={attachment.id} className="flex items-center gap-2 bg-muted/50 rounded-lg px-3 py-2 border border-border/50">
                    {getFileIcon(attachment.type)}
                    <span className="clinical-data text-sm truncate max-w-32">{attachment.name}</span>
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => removeAttachment(attachment.id)}
                      className="h-4 w-4 p-0 hover:bg-destructive/20 hover:text-destructive rounded-full"
                    >
                      <X className="h-3 w-3" />
                    </Button>
                  </div>
                ))}
              </div>
            </div>
          )}
          
          {/* Input Form */}
          <form onSubmit={handleSubmit} className="p-4">
            <div className="relative flex items-end gap-2 bg-muted/30 rounded-2xl border border-border/50 focus-within:border-primary/30 focus-within:bg-background/50 transition-all">
              {/* Attachment Button */}
              <div className="relative">
                <Tooltip>
                  <TooltipTrigger asChild>
                    <Button
                      type="button"
                      variant="ghost"
                      size="sm"
                      onClick={() => setShowAttachmentMenu(!showAttachmentMenu)}
                      className="h-10 w-10 rounded-xl hover:bg-muted/80 m-1"
                    >
                      <Paperclip className="h-4 w-4" />
                    </Button>
                  </TooltipTrigger>
                  <TooltipContent>
                    <p>Attach files</p>
                  </TooltipContent>
                </Tooltip>
                
                {/* Hidden File Input */}
                <input
                  type="file"
                  multiple
                  accept=".pdf,.doc,.docx,.txt,.jpg,.jpeg,.png,.csv"
                  onChange={handleFileUpload}
                  className="absolute inset-0 opacity-0 cursor-pointer"
                />
              </div>

              {/* Text Input */}
              <Textarea
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder="Ask about the analysis or workflow..."
                disabled={isLoading}
                className="flex-1 min-h-[40px] max-h-32 resize-none border-0 bg-transparent focus-visible:ring-0 focus-visible:ring-offset-0 py-3 px-0 clinical-data placeholder:text-muted-foreground/60"
                onKeyDown={(e) => {
                  if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    handleSubmit(e);
                  }
                }}
                rows={1}
              />

              {/* Voice Recording Button */}
              <Tooltip>
                <TooltipTrigger asChild>
                  <Button
                    type="button"
                    variant="ghost"
                    size="sm"
                    onClick={toggleRecording}
                    className={`h-10 w-10 rounded-xl m-1 ${
                      isRecording ? 'bg-destructive/20 text-destructive hover:bg-destructive/30' : 'hover:bg-muted/80'
                    }`}
                  >
                    {isRecording ? <MicOff className="h-4 w-4" /> : <Mic className="h-4 w-4" />}
                  </Button>
                </TooltipTrigger>
                <TooltipContent>
                  <p>{isRecording ? 'Stop recording' : 'Voice input'}</p>
                </TooltipContent>
              </Tooltip>

              {/* Send Button */}
              <Tooltip>
                <TooltipTrigger asChild>
                  <Button 
                    type="submit" 
                    disabled={(!input.trim() && attachments.length === 0) || isLoading}
                    size="sm"
                    className="h-10 w-10 rounded-xl m-1 bg-primary hover:bg-primary/90 disabled:opacity-30"
                  >
                    <Send className="h-4 w-4" />
                  </Button>
                </TooltipTrigger>
                <TooltipContent>
                  <p>Send message</p>
                </TooltipContent>
              </Tooltip>
            </div>
            
            {/* Helper Text */}
            <div className="flex items-center justify-between mt-2 px-2">
              <p className="clinical-data text-xs text-muted-foreground/70">
                Press Enter to send, Shift+Enter for new line
              </p>
              <p className="clinical-data text-xs text-muted-foreground/70">
                AI can help with clinical analysis and research
              </p>
            </div>
          </form>
        </div>
      </div>
    </TooltipProvider>
  );
}