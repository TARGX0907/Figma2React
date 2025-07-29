import os
from pathlib import Path
import re

def include_figma_pages_in_app(react_app_dir: str = None, app_js_path: str = None) -> dict:
    """
    Scans src/pages for all .jsx files, generates import statements, and updates App.js to render all pages.
    Args:
        react_app_dir: Path to the React app root directory (should contain src/pages)
        app_js_path: Path to App.js (default: src/App.js under react_app_dir)
    Returns:
        {success: bool, message: str, updated_files: list}
    """
    try:
        if not react_app_dir:
            return {"success": False, "error": "react_app_dir is required"}
        app_dir = Path(react_app_dir)
        pages_dir = app_dir / "src" / "pages"
        if not pages_dir.exists():
            return {"success": False, "error": f"Pages directory does not exist: {pages_dir}"}

        # Find all .jsx files in pages_dir
        page_files = sorted([f for f in pages_dir.glob("*.jsx") if f.is_file()])
        if not page_files:
            return {"success": False, "error": f"No .jsx files found in {pages_dir}"}

        # Generate import statements and component list
        imports = []
        components = []
        for idx, page_file in enumerate(page_files):
            comp_name = page_file.stem
            # Ensure valid JS identifier
            comp_name_clean = re.sub(r'[^a-zA-Z0-9_]', '_', comp_name)
            imports.append(f"import {comp_name_clean} from './pages/{page_file.name}';")
            components.append(f"      <{comp_name_clean} />")

        # Determine App.js path
        if not app_js_path:
            app_js_path = app_dir / "src" / "App.js"
        else:
            app_js_path = Path(app_js_path)
        if not app_js_path.exists():
            return {"success": False, "error": f"App.js not found: {app_js_path}"}

        # Read App.js
        with open(app_js_path, 'r', encoding='utf-8') as f:
            app_js_code = f.read()

        # Remove previous auto-generated imports and usages
        app_js_code = re.sub(r"// Figma Pages Imports Start[\s\S]*?// Figma Pages Imports End", '', app_js_code, flags=re.MULTILINE)
        app_js_code = re.sub(r"// Figma Pages Render Start[\s\S]*?// Figma Pages Render End", '', app_js_code, flags=re.MULTILINE)

        # Insert new imports after the last import
        import_block = '\n'.join(imports)
        import_marker = f"// Figma Pages Imports Start\n{import_block}\n// Figma Pages Imports End"
        app_js_code = re.sub(r'(import [^;]+;\s*)+$', r'\g<0>\n' + import_marker + '\n', app_js_code, count=1, flags=re.MULTILINE)

        # Insert render block inside the main div
        render_block = '\n'.join(components)
        render_marker = f"// Figma Pages Render Start\n{render_block}\n// Figma Pages Render End"
        app_js_code = re.sub(r'(<div className=\"App\">)', r'\1\n' + render_marker + '\n', app_js_code, count=1)

        # Write back to App.js
        with open(app_js_path, 'w', encoding='utf-8') as f:
            f.write(app_js_code)

        return {
            "success": True,
            "message": f"Included {len(page_files)} Figma pages in App.js.",
            "updated_files": [str(app_js_path)]
        }
    except Exception as e:
        return {"success": False, "error": str(e)}
