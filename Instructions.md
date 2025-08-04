# Figma to React Conversion: Concise Workflow

1. **Download Figma Design**
   - Use `download_figma_design(file_key, file_name)` to fetch and save the Figma JSON.
2. **Extract React Template**
   - Use `create_react_app(appName)` to set up the React project structure (includes src/components, src/pages, src/styles, public/images, progress.json).
3. **Get the Figma Page index:**
   - Use `get_page_index(downloaded_file, page_name)` to get the index of the page to convert to react-app. Prompt the user for the page-name.
4. **For Each Frame in the Page:**
   1. Get frame data: `get_figma_frame_details(page_no, frame_no, downloaded_file)`
   2. Download images: `download_figma_images(file_key, node_ids_names, images_location, appName)` using `image_node_ids` from step 1
   3. Get project structure: `get_project_structure(appName)`
   4. Check progress: `read_progress(appName)`
   5. If the frame requires more context, read next frame.
   6. Generate React code (see guidelines below)
   7. Update progress: `store_progress(appName, progress)`
   8. Update required modules in `appName/package.json`

**Guidelines for Code Generation:**
- Extract typography, color, and spacing to CSS variables/theme.
- Use Google Fonts or custom fonts as in Figma.
- Follow naming conventions (PascalCase for components, kebab-case for CSS).
- Optimize images, add alt text, use lazy loading.
- Ensure responsive design (CSS Grid, Flexbox, media queries):
  * If the Figma design is for mobile, implement responsive layouts that adapt to desktop/laptop screens as well and vice-versa.
  * Use relative units (%, em, rem) rather than fixed pixel values where appropriate
  * Apply appropriate max-width containers for larger screens
- Add accessibility (semantic HTML, ARIA, keyboard navigation).
- Map Figma interactions to React Router/state/hooks.
- Reuse styles via shared classes or styled-components.
- Handle missing assets and loading states.
- Add comments for custom logic; update README as needed.

**Progress Format:** (see appendix for full JSON)
- Track components, images, styles, pages, and pending requirements in `progress.json`.

**Final Output:**
- Clean, modular, responsive React project with routing and documented progress.

---
## Appendix: Progress JSON Format
```json
{
  "components": [
    { "component_name": "<ComponentName>", "description": "<Purpose>" }
  ],
  "images": [ "<ImageFileName>" ],
  "styles": [
    { "style_name": "<StyleName>", "description": "<Scope>" }
  ],
  "frame": [
    {
      "NodeId": "<NodeId>",
      "frame_no": "<FrameNumber>",
      "frame_name": "<FrameName>",
      "description": "<Summary>",
      "components": [ "<ComponentName1>" ],
      "styles": [ "<StyleName1>" ],
      "images": [ "<ImageFileName1>" ],
      "pending": [
        { "description": "<Pending task>", "parameters": ["<RelatedComponent>", "<LibraryOrTool>", "<OptionalNodeID>"] }
      ]
    }
  ],
  "app.js": {
    "description": "<Summary>",
    "components": [ "<ComponentName1>" ],
    "styles": [ "<StyleName1>" ],
    "images": [ "<ImageFileName1>" ],
    "pending": [
      { "description": "<Pending task>", "parameters": ["<RelatedComponent>", "<LibraryOrTool>", "<OptionalNodeID>"] }
    ]
  }
}
```