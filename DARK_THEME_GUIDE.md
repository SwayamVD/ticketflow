# Dark Theme Implementation Guide

## Quick Start

### Core Colors Reference

```
Dark Background:      #0f0f0f
Dark Surface:         #1a1a1a
Dark Border:          #2a2a2a
Dark Hover:           #222222
Dark Text:            #e0e0e0
Dark Text Muted:      #999999
Accent Teal Primary:  #1f8f82
Accent Teal Light:    #228678
```

### Tailwind Class Mappings

```
Background:    bg-[#0f0f0f]  or  bg-dark-bg
Surface:       bg-[#1a1a1a]  or  bg-dark-surface
Border:        border-dark-border
Text:          text-dark-text
Text Muted:    text-dark-text-muted
Accent:        text-accent-teal  or  hover:text-accent-teal-light
```

### Reusable Component Classes

#### Cards

```jsx
<div className="card-dark p-6">{/* Content */}</div>
```

#### Inputs

```jsx
<input className="input-dark" placeholder="..." />
<textarea className="input-dark" rows={4} />
```

#### Buttons

```jsx
<button className="btn-primary">Primary Action</button>
<button className="btn-secondary">Secondary Action</button>
<button className="btn-danger">Delete</button>
```

#### Badges

```jsx
<span className="badge-success">Success</span>
<span className="badge-danger">Error</span>
<span className="badge-warning">Warning</span>
<span className="badge-info">Info</span>
```

## SVG Icons

### Import All Icons

```jsx
import {
  IconTicket,
  IconPlus,
  IconSearch,
  IconArrowRight,
  IconCheck,
  IconAlertTriangle,
  IconShield,
  IconFilter,
  IconDownload,
  IconCopy,
  IconChevronDown,
  IconChevronUp,
  IconX,
  IconLoader,
  IconBarChart,
  IconZap,
  IconRefresh,
  IconMailAlert,
  IconEye,
  IconClock,
  IconTag,
} from "../utils/icons.jsx";
```

### Using Icons

#### Default Size (20x20)

```jsx
<IconCheck className="w-5 h-5 text-accent-teal" />
```

#### Custom Sizing

```jsx
<IconTicket className="w-6 h-6" />  {/* Larger */}
<IconX className="w-4 h-4" />        {/* Smaller */}
```

#### With Loading Animation

```jsx
<IconLoader className="w-5 h-5 animate-spin" />
```

#### Common Icon Combinations

**Header Actions**

```jsx
<IconZap className="w-5 h-5" />     {/* AI/Power */}
<IconRefresh className="w-4 h-4" /> {/* Reload */}
<IconChevronUp className="w-5 h-5" /> {/* Collapse */}
```

**Form Elements**

```jsx
<IconSearch className="w-5 h-5 text-dark-text-muted" /> {/* In label */}
<IconCopy className="w-4 h-4" />     {/* Copy button */}
<IconX className="w-4 h-4" />        {/* Clear field */}
```

**Navigation**

```jsx
<IconArrowRight className="w-4 h-4 rotate-180" /> {/* Back arrow */}
<IconArrowRight className="w-4 h-4" />           {/* Forward arrow */}
```

## Status & Priority Badge Colors

### Status Badges

```jsx
const statusColors = {
  open: "bg-[#2a3a4a] text-[#88bfff]", // Blue
  in_progress: "bg-[#3a3a2a] text-[#ffc75c]", // Yellow
  resolved: "bg-[#2a4a3d] text-[#a0e7e5]", // Teal
  closed: "bg-[#3a2a2a] text-[#888888]", // Gray
};
```

### Priority Badges

```jsx
const priorityColors = {
  Critical: "bg-[#4a2a2a] text-[#ff8888] border border-[#6a3a3a]", // Red
  High: "bg-[#4a3a2a] text-[#ffb366] border border-[#6a4a2a]", // Orange
  Medium: "bg-[#4a4a2a] text-[#ffd466] border border-[#6a6a2a]", // Yellow
  Low: "bg-[#2a4a3d] text-[#88ff88] border border-[#3a6a5a]", // Green
};
```

## Common Patterns

### Dark Card Container

```jsx
<div className="card-dark p-6 space-y-4">
  <h2 className="text-dark-text font-bold">Heading</h2>
  <p className="text-dark-text-muted">Description</p>
</div>
```

### Form Section

```jsx
<div>
  <label className="block text-sm font-medium text-dark-text mb-2">
    Label <span className="text-[#ff8888]">*</span>
  </label>
  <input className="input-dark w-full" />
</div>
```

### Action Bar

```jsx
<div className="flex gap-3 mt-6">
  <button className="btn-primary">Save</button>
  <button className="btn-secondary">Cancel</button>
  <button className="btn-danger">Delete</button>
</div>
```

### Empty State

```jsx
<div className="card-dark p-8 text-center">
  <IconSearch className="w-12 h-12 mx-auto text-dark-text-muted mb-4" />
  <p className="text-dark-text-muted">No items found</p>
</div>
```

### Error Message

```jsx
<div className="bg-[#4a2a2a] border border-[#6a3a3a] rounded-lg p-3">
  <p className="text-sm text-[#ff8888]">Error message here</p>
</div>
```

### Success Message

```jsx
<div className="bg-[#2a4a3d] border border-[#3a6a5a] rounded-lg p-3">
  <p className="text-sm text-[#a0e7e5]">Success message here</p>
</div>
```

### Loading State

```jsx
<div className="flex items-center gap-2 text-accent-teal">
  <IconLoader className="w-5 h-5 animate-spin" />
  <span>Loading…</span>
</div>
```

## Font Usage

All components automatically use **DM Sans** via the global CSS.

### Font Weights

- **Heading (h1, h2, h3)**: `font-bold` (700)
- **Labels & Important**: `font-semibold` (600)
- **Body Text**: `font-medium` (500) or default (400)

### Font Sizing

- **Page Headings**: `text-3xl`
- **Section Headings**: `text-xl`
- **Subheadings**: `text-lg`
- **Body**: `text-sm` or `text-base`
- **Small Text**: `text-xs`

## Hover & Interaction States

### Hover Effects

```jsx
{/* Card hover */}
<div className="card-dark hover:border-accent-teal transition-all">

{/* Text link hover */}
<button className="text-accent-teal hover:text-accent-teal-light transition">

{/* Button hover */}
<button className="btn-primary hover:bg-[#228678]">
```

### Focus States

```jsx
<input className="input-dark focus:border-[#4a9b8e] focus:ring-1 focus:ring-[#4a9b8e]" />
```

### Disabled States

```jsx
<button className="btn-primary disabled:opacity-50 disabled:cursor-not-allowed">
```

## Z-Index Hierarchy

- Header: `z-10`
- Default: (no z-index)
- Overlays: Use Tailwind defaults or custom z-50+

## Responsive Design

All components use Tailwind's responsive prefixes:

```jsx
<div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-4">
```

## Accessibility Notes

- All icons use `currentColor` for easy color inheritance
- Text contrast ratios > 4.5:1 (WCAG AA compliant)
- Icons sized appropriately: `w-5 h-5` for buttons, `w-4 h-4` for inline
- Semantic HTML: `<button>`, `<input>`, proper heading hierarchy
- Focus states visible with borders and rings
