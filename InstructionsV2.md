# Figma to React Conversion: Enhanced Workflow

1. **Download Figma Design**
   - Use `download_figma_design(file_key, file_name)` to fetch and save the Figma JSON.

2. **Extract React Template**
   - Use `create_react_app(appName)` to set up the React project structure (includes src/components, src/pages, src/styles, public/images, progress.json).

3. **Get the Figma Page index:**
   - Use `get_page_index(downloaded_file, page_name)` to get the index of the page to convert to react-app. Prompt the user for the page-name.

4. **Design System Analysis** *(NEW)*
   - Extract design tokens from all frames before individual conversion
   - Analyze color palette, typography scale, spacing system, and component patterns
   - Generate unified CSS variables and design system foundation

5. **For Each Frame in the Page:**
   1. Get frame data: `get_figma_frame_details(page_no, frame_no, downloaded_file)`
   2. **Component Pattern Analysis** *(NEW)*: Identify reusable components across frames
   3. Download images: `download_figma_images(file_key, node_ids_names, images_location, appName)` using `image_node_ids` from step 1
   4. **Asset Optimization** *(NEW)*: Categorize and optimize images (icons → SVG components, images → responsive formats)
   5. Get project structure: `get_project_structure(appName)`
   6. Check progress: `read_progress(appName)`
   7. **Layout Intelligence** *(NEW)*: Analyze layout patterns (Grid, Flexbox, Stack) for responsive design
   8. If the frame requires more context, read next frame.
   9. Generate React code (see enhanced guidelines below)
   10. Update progress: `store_progress(appName, progress)`
   11. Update required modules in `appName/package.json`

**Enhanced Guidelines for Code Generation:**

**Design System & Tokens:**
- Auto-extract and validate design tokens (colors, typography, spacing, borders) from Figma styles
- Generate CSS custom properties with consistent naming conventions
- Create design system documentation and theme files
- Ensure design token consistency across all components

**Component Architecture:**
- Apply atomic design methodology (atoms → molecules → organisms → templates → pages)
- Detect reusable component patterns and generate component library
- Create component variants and props mapping from Figma component properties
- Generate TypeScript interfaces for component props *(if TypeScript enabled)*

**Smart Layout & Responsive Design:**
- Analyze Figma layout constraints and auto-detect layout patterns (CSS Grid, Flexbox, Stack)
- Generate intelligent responsive breakpoints based on content and layout analysis
- Use container queries for component-level responsiveness
- Implement mobile-first responsive design with proper scaling for desktop/tablet
- Use relative units (%, em, rem, clamp()) and CSS functions for fluid design
- Apply appropriate max-width containers and content centering

**Enhanced Accessibility:**
- Generate semantic HTML structure based on content hierarchy and context
- Auto-create ARIA labels, descriptions, and landmarks
- Implement proper heading hierarchy (h1-h6) and document structure
- Add keyboard navigation patterns and focus management
- Generate skip links and screen reader optimizations
- Include color contrast validation and alternative text for images

**Interactive State & Navigation:**
- Map Figma prototype interactions to React Router navigation
- Generate state management patterns (useState, useContext, custom hooks)
- Convert hover/focus states to CSS transitions and React state
- Create loading states, error boundaries, and empty states
- Map Figma overlays and modals to React component patterns

**Performance & Optimization:**
- Implement code splitting and lazy loading for pages and heavy components
- Generate optimized import statements and bundle structure
- Add React.memo for expensive components and useMemo for complex calculations
- Implement image lazy loading and responsive image loading
- Create critical rendering path optimization

**Code Quality & Architecture:**
- Follow consistent naming conventions (PascalCase components, kebab-case CSS, camelCase variables)
- Generate comprehensive component documentation and prop tables
- Create reusable utility functions and custom hooks
- Add JSDoc comments for complex logic and component APIs
- Generate basic test file scaffolding *(optional)*
- Implement error boundaries and proper error handling

**Asset Pipeline:**
- Convert icons to optimized SVG React components with props (size, color, className)
- Generate responsive image components with srcset and WebP/AVIF formats
- Create image sprite sheets for icons and small graphics
- Implement proper alt text generation and image accessibility
- Optimize SVG files by removing unnecessary elements and attributes

**Progress Format:** (see enhanced appendix for full JSON)
- Track components, images, styles, pages, design tokens, and pending requirements in `progress.json`.
- Include component relationships, design system tokens, and accessibility compliance
- Track performance optimizations and responsive breakpoint implementations

**Final Output:**
- Clean, modular, accessible React project with comprehensive design system
- Optimized responsive layouts with intelligent breakpoints
- Performance-optimized code structure with proper state management
- Complete component library with documentation and type safety
- Documented progress with architectural decisions and implementation notes

---
## Enhanced Appendix: Progress JSON Format
```json
{
  "designSystem": {
    "tokens": {
      "colors": { "primary": "#6366F1", "secondary": "#8B5CF6" },
      "typography": { "fontFamily": "Inter", "scale": { "h1": "2.5rem" } },
      "spacing": { "scale": [4, 8, 16, 24, 32, 48, 64] },
      "borderRadius": { "sm": "4px", "md": "8px", "lg": "12px" }
    },
    "components": [
      {
        "pattern": "Button",
        "variants": ["primary", "secondary", "text"],
        "props": ["size", "variant", "disabled", "onClick"],
        "instances": 5
      }
    ]
  },
  "components": [
    { 
      "component_name": "<ComponentName>", 
      "description": "<Purpose>",
      "type": "atom|molecule|organism|template|page",
      "props": ["prop1", "prop2"],
      "dependencies": ["Component1", "Component2"],
      "accessibility": { "ariaLabels": true, "keyboardNav": true },
      "responsive": { "breakpoints": ["mobile", "tablet", "desktop"] }
    }
  ],
  "images": [
    {
      "filename": "<ImageFileName>",
      "type": "icon|image|illustration", 
      "optimized": true,
      "formats": ["svg", "webp", "avif"],
      "component": "<ImageComponentName>"
    }
  ],
  "styles": [
    { 
      "style_name": "<StyleName>", 
      "description": "<Scope>",
      "type": "layout|component|utility|theme",
      "responsive": true,
      "customProperties": ["--property-name"]
    }
  ],
  "performance": {
    "lazyLoading": ["Component1", "Component2"],
    "codeSplitting": ["Page1", "Page2"],
    "memoization": ["ExpensiveComponent"],
    "bundleOptimization": true
  },
  "accessibility": {
    "semanticHTML": true,
    "ariaCompliance": true,
    "keyboardNavigation": true,
    "colorContrast": "AA",
    "screenReaderOptimized": true
  },
  "frame": [
    {
      "NodeId": "<NodeId>",
      "frame_no": "<FrameNumber>",
      "frame_name": "<FrameName>",
      "description": "<Summary>",
      "layoutPattern": "grid|flexbox|stack",
      "components": [ "<ComponentName1>" ],
      "styles": [ "<StyleName1>" ],
      "images": [ "<ImageFileName1>" ],
      "interactions": [
        {
          "type": "navigation|modal|state",
          "trigger": "onClick|onHover|onFocus",
          "target": "<ComponentName|RoutePath>"
        }
      ],
      "responsive": {
        "mobile": "layout adjustments",
        "tablet": "layout adjustments", 
        "desktop": "original layout"
      },
      "pending": [
        { 
          "description": "<Pending task>", 
          "parameters": ["<RelatedComponent>", "<LibraryOrTool>", "<OptionalNodeID>"],
          "priority": "high|medium|low"
        }
      ]
    }
  ],
  "app.js": {
    "description": "<Summary>",
    "components": [ "<ComponentName1>" ],
    "styles": [ "<StyleName1>" ],
    "images": [ "<ImageFileName1>" ],
    "routing": {
      "pages": ["Page1", "Page2"],
      "navigation": "React Router v6",
      "lazyRoutes": true
    },
    "stateManagement": {
      "context": ["ThemeContext", "UserContext"],
      "customHooks": ["useAuth", "useTheme"],
      "globalState": "React Context|Redux|Zustand"
    },
    "pending": [
      { 
        "description": "<Pending task>", 
        "parameters": ["<RelatedComponent>", "<LibraryOrTool>", "<OptionalNodeID>"],
        "priority": "high|medium|low"
      }
    ]
  }
}