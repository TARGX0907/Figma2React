# Figma to React Conversion: Concise Workflow

1. **Download Figma Design**
   - Use `download_figma_design(file_key, file_name)` to fetch and save the Figma JSON.
2. **Extract React Template**
   - Use `create_react_app(appName)` to set up the React project structure (includes src/components, src/pages, src/styles, public/images, progress.json).
3. **Get the Figma Page index:**
   - Use `get_page_index(downloaded_file, page_name)` to get the index of the page to convert to react-app. Prompt the user for the page-name.
4. **Get the order of the frames in the specified page:**
   - Use `get_frames_order(downloaded_file: str, page_no: int, order_by: str = "flow")` to get the flow and order of frames.
5. **For Each Frame in the Page:**
   1. Get frame data: `get_figma_frame_details(page_no, frame_no, downloaded_file)`.
   2. Download images: `download_figma_images(file_key, node_ids_names, images_location, appName)` using `image_node_ids` from step 1.
   3. Get project structure: `get_project_structure(appName)`.
   4. Check progress: `read_progress(appName)`.
   5. Generate React code (see guidelines below).
   6. If the frame has no navigation interactions linking to other frames, generate it as a standalone page/component. Only implement routing connections when processing frames that have explicit navigation interactions (clicks, transitions) to other frames in the design.
   7. Update progress: `store_progress(appName, progress)`.
   8. Update required modules in `appName/package.json`.

**Guidelines for Code Generation:**
- before generating any code and modifying the files, analyze the existing codebase and relevant assets to avoid duplication and redundant code generation.
- In case files already present then check the content in detail before modifying anything.
- Focus on generating maintainable UI components than business logic as developer will fill in the logic needed.
- Extract typography, color, and spacing to CSS variables/theme.
- Ensure responsive design (CSS Grid, Flexbox, media queries):
  * Use relative units (%, em, rem) rather than fixed pixel values
  * Apply appropriate max-width containers for larger screens
- Add accessibility (semantic HTML, ARIA, keyboard navigation).
- Map Figma interactions to React patterns:
  * Navigation interactions → React Router (useNavigate, Link components)
  * Form interactions → onSubmit, onChange handlers, validation
  * State changes → useState, useReducer, useContext for global state
- Reuse styles via shared classes. Ensure proper paths for imports.
- Update progress: `store_progress(appName, progress)`.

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
  "interactions": [
    {
      "interaction_name": "<InteractionName>",
      "type": "<click|hover|scroll|navigation>",
      "description": "<What it does>",
      "source": "<ComponentOrElement>",
      "target": "<ComponentOrPage>",
      "parameters": ["<param1>", "<param2>"],
      "status": "<pending|complete>"
    }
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
      "interactions": [
        {
          "interaction_name": "<InteractionName>",
          "type": "<click|hover|scroll|navigation>",
          "description": "<What it does>",
          "source": "<ComponentOrElement>",
          "target": "<ComponentOrPage>",
          "parameters": ["<param1>", "<param2>"],
          "status": "<pending|complete>"
        }
      ],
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
    "interactions": [
      {
        "interaction_name": "<InteractionName>",
        "type": "<routing|state-management|form-handling|api-calls>",
        "description": "<What it does>",
        "implementation": "<React Router|useState|useEffect|axios>",
        "status": "<pending|complete>"
      }
    ],
    "pending": [
      { "description": "<Pending task>", "parameters": ["<RelatedComponent>", "<LibraryOrTool>", "<OptionalNodeID>"] }
    ]
  }
}
```