# SWIFT Platform UI/UX Scoping Document
## Medical Knowledge Distillation System with Unified Agent Display

**Version**: 3.0  
**Date**: September 2025  
**Design System**: shadcn/ui with AI Elements  
**Platform**: SWIFT Medical Knowledge Platform

---

## Executive Summary

The SWIFT platform UI delivers a sophisticated three-column adaptive interface optimized for medical professionals. The left navigation (fluid, collapsible) provides module selection, comprehensive history management with search and filters, and user settings. The middle area displays real-time unified agent processing with reasoning visualization (top 40%) and editable synthesized output (bottom 60%). The right column (fluid, resizable) features an advanced AI chat assistant with PDF attachment capabilities based on shadcn/ui AI components. This design emphasizes transparency in AI processing through real-time reasoning displays, allowing clinicians to understand and trust the knowledge synthesis process. The interface maintains WCAG 2.1 AA compliance while supporting keyboard navigation and voice input for efficiency in clinical settings.

---

## Component Inventory

### 1. Left Navigation Column (Fluid width: 250-350px, collapsible to 64px)

#### 1.1 Brand Identity Section
**Component**: Logo Container  
**shadcn/ui Base**: Card + custom branding  
**Purpose**: Application identity and home navigation  
**States**: Default, Hover (subtle scale: 1.02), Collapsed (icon only)  
**Properties**:
- Height: 64px
- Logo size: 140x32px (collapsed: 32x32px)
- Background: Transparent with bottom border
- Padding: 16px
**Accessibility**: 
- Focusable link to dashboard
- aria-label="SWIFT Medical Platform Home"
- Keyboard shortcut: Alt+H
**Variants**: Full logo vs icon-only when collapsed  
**Custom Extensions**: Animated collapse transition (200ms ease)

#### 1.2 Module Navigation System
**Component**: Module Selector  
**shadcn/ui Base**: NavigationMenu + Badge + Tooltip  
**Purpose**: Primary navigation between SWIFT modules  
**States**: Default, Hover, Active, Processing, Disabled  
**Properties**:
- Item height: 48px
- Icon size: 20px
- Font: 14px medium
- Active indicator: 3px left border accent
- Processing badge: pulsing dot
**Accessibility**: 
- Role="navigation"
- Aria-current="page" for active
- Keyboard navigation: Tab/Arrow keys
- Tooltips on hover/focus
**Variants**:
- SWIFT-C (Clinical) - Stethoscope icon - Green accent
- SWIFT-R (Radiology) - Scan icon - Blue accent  
- SWIFT-G (Guidelines) - ClipboardList icon - Purple accent
**Custom Extensions**: 
- Module status indicator (idle/processing/complete)
- Recent activity timestamp

#### 1.3 History Management Panel
**Component**: Article History Table  
**shadcn/ui Base**: Table + Input + Select + Pagination + Sheet  
**Purpose**: Access and manage all generated SWIFT articles  
**States**: Default, Searching, Filtering, Loading  
**Properties**:
- Expandable section with icon indicator
- Compact table view with hover actions
- Row height: 36px
- Column sorting indicators
- Pagination controls at bottom
**Accessibility**: 
- Sortable column headers with ARIA labels
- Keyboard navigation through rows
- Screen reader announcements for filters
**Features**:

##### 1.3.1 Search Bar
- **Component**: Search Input with debounce
- **Properties**: Icon prefix, clear button, 300ms debounce
- **Placeholder**: "Search articles..."

##### 1.3.2 Filter Controls
- **Module Filter**: Dropdown (All, SWIFT-C, SWIFT-R, SWIFT-G)
- **Date Range**: Date picker with presets (Today, Week, Month, All)
- **Status Filter**: Chips (Draft, Complete, Exported)
- **Tag Filter**: Multi-select for custom tags

##### 1.3.3 History Table
**Columns**:
- **Title** (sortable): Truncated with tooltip
- **Module** (sortable): Badge with color coding
- **Date** (sortable): Relative time (e.g., "2 hours ago")
- **Status** (sortable): Icon with label
- **Actions**: Icon buttons (View, Edit, Delete, Export)

**Row Actions**:
- Single click: Preview in modal
- Double click: Load in editor
- Right click: Context menu

##### 1.3.4 Pagination
- **Component**: Pagination with page size selector
- **Options**: 10, 25, 50 items per page
- **Navigation**: First, Previous, Page numbers, Next, Last

**Custom Extensions**:
- Bulk actions (select multiple for export/delete)
- Quick preview on hover
- Version comparison view
- Favorites/pinning system
- Auto-save drafts indication

#### 1.4 Settings Section
**Component**: Settings Accordion  
**shadcn/ui Base**: Accordion + Switch + Select  
**Purpose**: User preferences and configuration  
**States**: Expanded, Collapsed, Modified  
**Properties**:
- Nested accordion structure
- Save/Cancel buttons when modified
**Accessibility**: Proper ARIA expansion states  
**Variants**:
- API Configuration
- Display Preferences
- Export Options
**Custom Extensions**: API key validation indicators

#### 1.5 User Profile Module
**Component**: Profile Card  
**shadcn/ui Base**: Card + Avatar + DropdownMenu  
**Purpose**: Account management and status  
**States**: Default, Menu open  
**Properties**:
- Avatar size: 40px
- Name truncation with ellipsis
- Role/department display
**Accessibility**: Escape key closes menu  
**Variants**: With/without profile image  
**Custom Extensions**: Quick status update

---

### 2. Middle Content Area (Fluid width, responsive)

#### 2.1 Context Header Bar
**Component**: Smart Header  
**shadcn/ui Base**: Card + Breadcrumb + Button + CommandMenu  
**Purpose**: Context navigation and primary actions  
**States**: Default, Loading, Command mode  
**Properties**:
- Height: 56px
- Sticky positioning
- Glass morphism effect
- Command palette trigger (Cmd+K)
**Accessibility**: Landmark navigation  
**Variants**: With/without breadcrumbs  
**Custom Extensions**: 
- Smart search with medical term autocomplete
- Quick action buttons contextual to current task
- Real-time save indicator

#### 2.2 Unified Agent Processing Display (Top 40% - min 300px)
**Component**: Agent Reasoning Visualizer  
**shadcn/ui Base**: Card + Progress + ScrollArea + Collapsible + Tabs  
**Purpose**: Real-time visualization of unified agent reasoning and processing  
**States**: Idle, Initializing, Processing, Complete, Error, Paused  
**Properties**:
- Single unified view with tabbed sections
- Expandable reasoning logs
- Progress visualization: multi-step indicator
- Auto-expand on significant activity
- Maximum height: 50% of viewport
**Accessibility**: 
- Live region announcements (aria-live="polite")
- Status changes announced
- Keyboard navigation through sections

##### 2.2.1 Main Progress Header
**Component**: Process Status Bar  
**Properties**:
- Overall progress: 0-100% with stages
- Current stage label with icon
- Elapsed time and estimated remaining
- Token usage meter with cost
- Pause/Resume/Cancel buttons

##### 2.2.2 Reasoning Display Tabs
**Component**: Tabbed Log Viewer  
**shadcn/ui Base**: Tabs + ScrollArea + Badge  
**Tabs**:
- **Current Process**: Active reasoning with syntax highlighting
- **Research Log**: Sources found, relevance scoring
- **Synthesis Log**: Content generation decisions
- **Validation Log**: Quality checks and corrections
- **Full History**: Complete session log

**Features per Tab**:
- Collapsible sections for each reasoning step
- Timestamp for each entry
- Confidence scores where applicable
- Color-coded by importance (info/warning/success)
- Copy button for specific reasoning blocks
- Search within logs functionality

##### 2.2.3 Interactive Controls Panel
**Component**: Agent Control Strip  
**Properties**:
- Processing speed slider (Fast/Balanced/Thorough)
- Confidence threshold adjustment
- Evidence level selector
- Regenerate with parameters button
- Export reasoning button

**Visual Progress Indicators**:
- **Multi-step Progress Bar**: Shows current position in pipeline
- **Stage Indicators**: Research → Analysis → Writing → Validation → Complete
- **Sub-process Spinner**: For current active task
- **Success/Warning Badges**: Per completed stage

**Real-time Reasoning Display Features**:
- **Auto-scroll**: Follows latest reasoning entry
- **Syntax Highlighting**: Medical terms, citations, confidence scores
- **Expandable Details**: Click to expand complex reasoning
- **Connection Visualization**: Shows data flow between stages
- **Pause on Hover**: Stops auto-scroll for reading

**WebSocket Integration**:
- Real-time streaming of reasoning text
- Status updates every 500ms
- Buffer for smooth display
- Reconnection handling
- Offline queue for updates

#### 2.3 Resizable Divider
**Component**: Smart Divider  
**shadcn/ui Base**: Separator + Custom drag handle  
**Purpose**: Adjust split between sections  
**States**: Default, Hover, Dragging, Locked  
**Properties**:
- Height: 6px on hover, 2px default
- Double-click to reset (40/60 split)
- Keyboard adjustable: Shift+↑↓
- Min constraints: 200px each section
**Accessibility**: ARIA role="separator"  
**Custom Extensions**: 
- Save position preference
- Snap to common ratios

#### 2.4 Enhanced Output Editor (Bottom 60% - min 400px)
**Component**: Medical Content Editor  
**shadcn/ui Base**: Card + Custom Editor + Toolbar + Tabs  
**Purpose**: Display and edit synthesized SWIFT articles  
**States**: Read-only, Editing, Validating, Saving, Comparing  
**Properties**:
- Markdown with medical syntax highlighting
- Split view: Edit | Preview
- Version history sidebar
- Citation management
- Medical term tooltips
**Accessibility**: 
- Screen reader friendly editing
- Keyboard shortcuts documented
- Focus management in toolbar
**Variants**:
- Markdown view with syntax
- Preview with rendered formatting
- Split view (50/50)
- Diff view for comparisons
**Custom Extensions**:
- Medical terminology autocomplete with UMLS
- Evidence level badges inline
- Citation insertion tool with PubMed search
- Image placeholder drag-and-drop
- Section templates per module (SWIFT-C/R/G)
- Export to clinical formats (PDF, DOCX, HL7)
- Track changes mode

---

### 3. Right Column - Advanced AI Assistant (Fluid width: 300-400px, collapsible)

#### 3.1 AI Assistant Header
**Component**: Assistant Control Bar  
**shadcn/ui Base**: Card + Select + Badge + Button  
**Purpose**: AI model selection and controls  
**States**: Online, Processing, Offline, Error  
**Properties**:
- Height: 56px
- Model selector with descriptions
- Status indicator with latency
- Collapse/Expand toggle
**Accessibility**: Status announced to screen readers  
**Variants**: Different AI models available  
**Custom Extensions**:
- Model performance metrics
- Token usage display

#### 3.2 Enhanced Chat Interface
**Component**: AI Chat Container  
**shadcn/ui Base**: Chat component from shadcn-chatbot-kit  
**Purpose**: Interactive AI assistance with medical context  
**States**: Idle, Listening, Thinking, Responding, Error  
**Properties**:
- Dynamic height: calc(100vh - 250px)
- Message grouping by conversation
- Syntax highlighting for medical terms
- Collapsible reasoning sections
- Source citations with links
**Accessibility**: 
- ARIA live regions for new messages
- Keyboard navigation through history
**Message Types**:
- User Message (right-aligned)
- AI Response (left-aligned)
- System Alert (centered)
- Tool Call (special formatting)
- Reasoning Block (collapsible)
**Custom Extensions**:
- Medical literature citations
- Drug interaction warnings
- Diagnostic suggestion trees
- Message rating system

#### 3.3 Advanced Input Interface
**Component**: Multi-Modal Input  
**shadcn/ui Base**: Textarea + Button + FileUpload  
**Purpose**: Rich input with attachments  
**States**: Empty, Typing, Recording, Uploading, Sending  
**Properties**:
- Auto-resize: 40px to 180px
- File attachment zone
- Voice input button
- Command shortcuts (/)
**Accessibility**: 
- Proper labels for screen readers
- Keyboard shortcuts (Ctrl+Enter to send)
**Features**:
- Text input with markdown support
- PDF attachment for medical documents
- Voice input (speech-to-text)
- Quick action templates
**Custom Extensions**:
- PDF parsing and preview
- Medical image upload with DICOM support
- Lab result extraction
- Clinical guideline lookup

#### 3.4 PDF Attachment Panel
**Component**: Document Viewer  
**shadcn/ui Base**: Card + Tabs + ScrollArea  
**Purpose**: View and reference attached medical documents  
**States**: No attachments, Loading, Loaded, Processing  
**Properties**:
- Collapsible panel below input
- Thumbnail previews
- Page navigation
- Text extraction status
**Accessibility**: Document structure preserved  
**Features**:
- Multi-file support (up to 5 PDFs)
- Page preview with zoom
- Text selection and citation
- Key point extraction
**Custom Extensions**:
- Medical form recognition
- Lab result parsing
- Radiology report extraction

#### 3.5 Suggestion System
**Component**: Smart Suggestions  
**shadcn/ui Base**: Card + Button  
**Purpose**: Context-aware query suggestions  
**States**: Hidden, Visible, Loading  
**Properties**:
- Position: Above input area
- Max 4 suggestions
- Icon categorization
**Accessibility**: Tab navigation  
**Suggestion Types**:
- Related queries
- Follow-up questions
- Evidence requests
**Custom Extensions**:
- Module-specific suggestions
- Recent query history

---

## Information Architecture

### Component Hierarchy
```
Application Shell
├── Left Navigation (Fluid, Collapsible)
│   ├── Brand Identity
│   ├── Module Navigation
│   │   ├── SWIFT-C
│   │   ├── SWIFT-R
│   │   └── SWIFT-G
│   ├── History Management
│   │   ├── Search Bar
│   │   ├── Filters
│   │   ├── History Table
│   │   └── Pagination
│   ├── Settings
│   └── User Profile
├── Middle Content (Fluid, Primary)
│   ├── Context Header
│   ├── Agent Processing (40%)
│   │   ├── Progress Header
│   │   ├── Reasoning Tabs
│   │   └── Controls
│   ├── Divider
│   └── Output Editor (60%)
│       ├── Toolbar
│       ├── Content Area
│       └── Status Bar
└── Right AI Assistant (Fluid, Collapsible)
    ├── Assistant Header
    ├── Chat Messages
    ├── Input Area
    ├── PDF Viewer
    └── Suggestions
```

### Data Flow Architecture
```
User Query → Module Selection → Agent Processing
    ↓              ↓                    ↓
History Save ← Output Editor ← Unified Reasoning Display
    ↓              ↓                    ↓
Export/Share ← AI Assistant ← Real-time Updates
```

---

## Responsive Behavior

### Breakpoint Strategy
```css
--breakpoint-2xl: 1920px;  /* Medical workstations */
--breakpoint-xl: 1536px;   /* Standard desktops */
--breakpoint-lg: 1280px;   /* Laptops */
--breakpoint-md: 1024px;   /* Tablets */
--breakpoint-sm: 768px;    /* Mobile devices */
```

### Desktop (≥1536px) - Medical Workstation
- Three-column layout with fluid side panels
- Full agent reasoning display
- History table with all columns
- Editor in split view
- AI assistant expanded

### Laptop (1280px - 1535px) - Standard Clinical
- Right assistant collapses to toggle
- Left navigation slightly narrower
- History table with essential columns
- Agent display remains full
- Editor supports split view

### Tablet (1024px - 1279px) - Portable
- Both side columns become overlays
- Tab navigation for modules
- History in modal view
- Agent display simplified
- Editor single view

### Mobile (≤767px) - Point-of-Care
- Single column layout
- Bottom navigation
- History as separate screen
- Agent status minimized
- Read-focused editor
- AI assistant as FAB

---

## Technical Considerations

### Required shadcn/ui Components
```bash
# Core component installation
npx shadcn-ui@latest add table pagination sheet
npx shadcn-ui@latest add input date-picker
npx shadcn-ui@latest add card button avatar badge
npx shadcn-ui@latest add tabs collapsible
npx shadcn-ui@latest add progress scroll-area
npx shadcn-ui@latest add separator textarea
npx shadcn-ui@latest add command popover

# Chat components
npm install @shadcn/chatbot-kit
```

### Component Dependencies
- Left Navigation: User auth state, history database
- Agent Display: WebSocket for real-time updates
- Output Editor: Markdown parser, syntax highlighter
- AI Assistant: Streaming API support
- History Table: Backend pagination API

### Theme Configuration
```css
:root {
  /* SWIFT Brand Colors */
  --swift-primary: 220 70% 45%;
  --swift-clinical: 145 70% 40%;
  --swift-radiology: 210 70% 45%;
  --swift-guidelines: 270 60% 50%;
  
  /* Fluid Layout Variables */
  --nav-width-min: 250px;
  --nav-width-max: 350px;
  --nav-collapsed: 64px;
  --assistant-width-min: 300px;
  --assistant-width-max: 400px;
  --header-height: 56px;
}
```

### Performance Optimizations
1. Virtual scrolling for history table
2. Lazy loading of agent logs
3. Debounced search inputs
4. Memoized component renders
5. WebSocket connection pooling
6. Chunked reasoning display
7. Progressive PDF loading

### Accessibility Checklist
- ✅ WCAG 2.1 AA color contrast
- ✅ Full keyboard navigation
- ✅ Screen reader optimized
- ✅ Focus management
- ✅ Skip navigation links
- ✅ Reduced motion support
- ✅ Text scaling to 200%
- ✅ Voice input alternatives
- ✅ Clear error messaging

---

## Appendix A: Component State Matrix

| Component | States | Transitions | Duration |
|-----------|--------|-------------|----------|
| Agent Display | Idle → Processing → Complete | Fade | 300ms |
| History Row | Default → Hover → Selected | Background | 150ms |
| AI Message | Sending → Sent → Read | Slide | 200ms |
| Navigation | Expanded → Collapsed | Width | 250ms |
| Editor | Read → Edit → Save | None | Instant |

## Appendix B: Keyboard Shortcuts

| Action | Shortcut | Context |
|--------|----------|---------|
| Command Palette | Cmd/Ctrl + K | Global |
| Toggle AI Assistant | Cmd/Ctrl + / | Global |
| Toggle Navigation | Cmd/Ctrl + B | Global |
| Open History | Cmd/Ctrl + H | Global |
| Switch Module | Cmd/Ctrl + 1/2/3 | Global |
| Save Article | Cmd/Ctrl + S | Editor |
| Export | Cmd/Ctrl + Shift + E | Editor |
| Search History | Cmd/Ctrl + F | History |
| New Query | Cmd/Ctrl + N | Global |

---

## Document Version History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 3.0 | Sept 2025 | UI/UX Team | Unified agent display, fluid columns, history management |
| 2.0 | Sept 2025 | UI/UX Team | AI assistant and agent visualization |
| 1.0 | Sept 2025 | UI/UX Team | Initial scoping |

---

*This document provides comprehensive specifications for the SWIFT platform UI/UX, emphasizing unified agent visualization, flexible layouts, and comprehensive history management while maintaining clinical usability and shadcn/ui design principles.*
