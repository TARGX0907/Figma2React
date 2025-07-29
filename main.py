import os
import sys
from typing import Any, Dict, List
from fastmcp import FastMCP
import httpx
import json
import re
from pathlib import Path
import logging
import time
import asyncio
import shutil
import zipfile

# Configure logging to include stderr output for MCP debugging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stderr),  # Changed to stderr for MCP visibility
        logging.FileHandler('figma2react.log')
    ]
)

logger = logging.getLogger("Figma2React")

# Log startup
logger.info("Starting Figma2React MCP Server...")

try:
    mcp = FastMCP("Figma2React4")
    logger.info("FastMCP instance created successfully")
except Exception as e:
    logger.error(f"Failed to create FastMCP instance: {e}")
    sys.exit(1)

# Helper functions

async def make_figma_request(endpoint: str, headers: Dict[str, str] = None, params: Dict[str, Any] = None) -> Dict[str, Any]:
    """Make an authenticated request to Figma API with consistent error handling"""
    url = "https://api.figma.com/v1/" + endpoint
    
    if headers is None:
        headers = {}
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(url, headers=headers, params=params or {})
            response.raise_for_status()
            return response.json()
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 403:
            return {"error": "Access denied. Check if the file is public or you have permission."}
        elif e.response.status_code == 404:
            return {"error": "File not found. Check if the URL is correct."}
        else:
            return {"error": f"HTTP error {e.response.status_code}: {e.response.text}"}
    except httpx.RequestError as e:
        return {"error": f"Request error: {str(e)}"}
    except Exception as e:
        logger.error(f"Unexpected error in make_figma_request: {e}")
        return {"error": f"Unexpected error: {str(e)}"}
        
async def download_single_image(image_url: str, output_dir: str, node_id: str, 
                                   image_format: str) -> Dict[str, Any]:
    """Download a single image from URL"""
    try:
        if not image_url or image_url == "null":
            return {"error": f"Invalid image URL for node {node_id}: {image_url}"}
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(image_url)
            response.raise_for_status()
            
            # Clean node_id for filename (replace : with -)
            clean_node_id = node_id.replace(":", "-")
            filename = f"{clean_node_id}.{image_format}"
            file_path = Path(output_dir) / filename
            
            if len(response.content) == 0:
                return {"error": f"Empty response for image {node_id}"}
            
            # Create directory if it doesn't exist
            file_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(file_path, "wb") as f:
                f.write(response.content)
            
            return {
                "file_path": str(file_path),
                "url": image_url,
                "format": image_format,
                "size_bytes": len(response.content)
            }
            
    except Exception as e:
        logger.error(f"Failed to download image {node_id}: {e}")
        return {"error": f"Failed to download image: {str(e)}"}

# Helper function that can be called internally without MCP wrapper
async def _download_figma_images_internal(file_key: str, node_ids: List[str], 
                                        output_dir: str = "images", image_format: str = "png", 
                                        scale: float = 1.0) -> Dict[str, Any]:
    """Internal helper for downloading images from Figma nodes"""
    if not node_ids:
        return {"error": "No node IDs provided"}
    
    # Get Figma token
    token = os.getenv('FIGMA_TOKEN')
    if not token:
        return {"error": "Figma token is required. Set FIGMA_TOKEN environment variable."}
    
    headers = {
        "X-Figma-Token": token,
        "Content-Type": "application/json"
    }
    
    # Create output directory
    try:
        Path(output_dir).mkdir(parents=True, exist_ok=True)
    except Exception as e:
        return {"error": f"Failed to create output directory: {str(e)}"}
    
    params = {
        "ids": ",".join(node_ids),
        "format": image_format,
        "scale": str(scale)
    }
    
    try:
        # Get image URLs
        data = await make_figma_request(f"images/{file_key}", headers, params)
        
        if "error" in data:
            return {"success": False, "error": data["error"]}
        
        if "err" in data and data["err"] is not None:
            return {"success": False, "error": f"Figma API error: {data['err']}"}
        
        # Download images
        downloaded_images = {}
        failed_downloads = {}
        
        for node_id, image_url in data.get("images", {}).items():
            if image_url:
                image_data = await download_single_image(image_url, output_dir, node_id, image_format)
                if "error" not in image_data:
                    downloaded_images[node_id] = image_data
                else:
                    failed_downloads[node_id] = image_data["error"]
        
        return {
            "success": True,
            "downloaded_count": len(downloaded_images),
            "failed_count": len(failed_downloads),
            "images": downloaded_images,
            "failed_images": failed_downloads,
            "output_directory": output_dir
        }
        
    except Exception as e:
        logger.error(f"Image download failed: {e}")
        return {"success": False, "error": f"Image download failed: {str(e)}"}

@mcp.tool(description="Convert Figma file to JSON with customizable depth and vector path options")
async def figma_to_json(
    figma_url: str,
    depth: int = None,
    include_vector_paths: bool = False,
    output_file: str = "figma_data.json"
) -> dict:
    """
    Convert Figma file to structured JSON.
    
    Args:
        figma_url: Figma design URL
        depth: Traversal depth (1+ or None for unlimited, default: None)
        include_vector_paths: Include SVG path data for vector shapes (default: False)
        output_file: Output JSON file path
    
    Returns: {success: bool, file_path: str, file_size: int}
    """
    try:
        logger.info(f"Converting Figma URL to JSON: {figma_url}")
        
        file_key_match = re.search(r'/design/([a-zA-Z0-9]+)', figma_url)
        if not file_key_match:
            return {"success": False, "error": "Invalid Figma URL format"}
        
        file_key = file_key_match.group(1)
        logger.info(f"Extracted file key: {file_key}")
        
        endpoint = f"files/{file_key}"
        params = {}
        
        if depth is not None and depth > 0:
            params["depth"] = max(depth, 1)  
        if include_vector_paths:
            params["geometry"] = "paths"
        
        token = os.getenv('FIGMA_TOKEN')
        if not token:
            return {"success": False, "error": "Figma token is required. Set FIGMA_TOKEN environment variable."}
        
        headers = {
            "X-Figma-Token": token,
            "Content-Type": "application/json"
        }
        
        logger.info(f"Making Figma API request with params: {params}")
        figma_data = await make_figma_request(endpoint, headers=headers, params=params)
        
        # Check if the API request returned an error
        if "error" in figma_data:
            return {"success": False, "error": figma_data["error"]}

        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(figma_data, f, indent=2, ensure_ascii=False)
        
        file_size = output_path.stat().st_size
        logger.info(f"Successfully wrote JSON to {output_path} ({file_size} bytes)")
        
        return {
            "success": True,
            "file_path": str(output_path.absolute()),
            "file_size": file_size,
            "depth_used": params.get("depth", "unlimited"),
            "vector_paths_included": include_vector_paths,
            "api_params": params
        }
        
    except Exception as e:
        logger.error(f"Conversion failed: {e}")
        return {"success": False, "error": f"Conversion failed: {str(e)}"}

@mcp.tool(description="Download images from specific nodes as PNG/JPG/SVG")
async def download_figma_images(file_key: str, node_ids: List[str], 
                              output_dir: str = "images", image_format: str = "png", 
                              scale: float = 1.0) -> Dict[str, Any]:
    """
    Download images from Figma nodes.
    
    Args:
        file_key: Figma file key
        node_ids: List of node IDs to download as images
        output_dir: Output directory for images (default: "images")
        image_format: Image format - png, jpg, or svg (default: "png")
        scale: Image scale factor (default: 1.0)
    
    Returns: Dict with success status, counts, and image details
    """
    logger.info(f"Downloading images for file_key: {file_key}, nodes: {node_ids}")
    return await _download_figma_images_internal(file_key, node_ids, output_dir, image_format, scale)

@mcp.tool(description="Create a React app from a pre-bundled template")
async def create_react_app(
    app_name: str = "react_app",
    use_typescript: bool = False
) -> Dict[str, Any]:
    """
    Create a standard React app instantly using a pre-bundled template.
    
    Args:
        app_name: Name of the React app directory
        use_typescript: Currently ignored (future support possible)
    
    Returns:
        {success: bool, message: str, output_directory: str, creation_time_seconds: float}
    """
    import shutil
    import zipfile
    
    start_time = time.time()
    template_zip = Path(__file__).parent / "react-template.zip"
    output_path = Path(app_name)

    try:
        logger.info(f"Creating React app '{app_name}' from template...")
        
        # Check if template exists
        if not template_zip.exists():
            return {
                "success": False,
                "error": f"Template zip not found: {template_zip}"
            }

        # Remove existing directory if it exists
        if output_path.exists():
            logger.info(f"Removing existing directory: {output_path}")
            shutil.rmtree(output_path)

        # Extract template
        logger.info(f"Extracting template to temporary location...")
        with zipfile.ZipFile(template_zip, 'r') as zip_ref:
            zip_ref.extractall(".")

        # Handle different possible extracted directory names
        possible_dirs = ["react-template", "template", app_name]
        extracted_dir = None
        
        for dir_name in possible_dirs:
            temp_dir = Path(dir_name)
            if temp_dir.exists() and temp_dir.is_dir():
                extracted_dir = temp_dir
                break
        
        if not extracted_dir:
            # If no standard directory found, look for any new directory
            current_dirs = [d for d in Path(".").iterdir() if d.is_dir() and d.name not in [app_name]]
            if current_dirs:
                extracted_dir = current_dirs[0]  # Take the first one
        
        if not extracted_dir or not extracted_dir.exists():
            return {
                "success": False,
                "error": "Could not find extracted template directory"
            }

        # Rename extracted folder to target app name
        logger.info(f"Renaming {extracted_dir} to {output_path}")
        extracted_dir.rename(output_path)

        # Update package.json with new app name
        package_json_path = output_path / "package.json"
        if package_json_path.exists():
            logger.info("Updating package.json with new app name...")
            try:
                with open(package_json_path, 'r', encoding='utf-8') as f:
                    package_data = json.load(f)
                
                # Update the name field
                package_data["name"] = app_name
                
                # Optionally update description
                if "description" in package_data:
                    package_data["description"] = f"React app: {app_name}"
                
                with open(package_json_path, 'w', encoding='utf-8') as f:
                    json.dump(package_data, f, indent=2, ensure_ascii=False)
                
                logger.info("Successfully updated package.json")
            except Exception as e:
                logger.warning(f"Failed to update package.json: {e}")
        else:
            logger.warning("package.json not found in template")

        total_time = time.time() - start_time
        logger.info(f"React app '{app_name}' created successfully in {total_time:.2f} seconds")

        return {
            "success": True,
            "message": f"React app '{app_name}' created successfully from template. Run 'npm install' to install dependencies.",
            "output_directory": str(output_path.absolute()),
            "creation_time_seconds": round(total_time, 2),
            "template_used": str(template_zip),
            "package_json_updated": package_json_path.exists()
        }

    except zipfile.BadZipFile:
        return {
            "success": False,
            "error": f"Invalid zip file: {template_zip}"
        }
    except Exception as e:
        logger.error(f"Failed to create React app: {e}")
        # Cleanup on failure
        if output_path.exists():
            try:
                shutil.rmtree(output_path)
            except Exception:
                pass
        return {
            "success": False,
            "error": f"Failed to create React app: {str(e)}"
        }

@mcp.tool(description='Get number of pages and starting page number in the Figma file')
async def get_figma_pages_count(
    figma_json_file: str = "figma_data.json"
) -> Dict[str, Any]:
    """
    Get the number of pages and starting page number in the Figma file.
    
    Args:
        figma_json_file: Path to the downloaded Figma JSON file (default: "figma_data.json")
    
    Returns:
        {success: bool, page_count: int, start_page_number: int}
    """
    try:
        logger.info(f"Getting page count from Figma JSON file: {figma_json_file}")
        
        # Check if JSON file exists
        json_path = Path(figma_json_file)
        if not json_path.exists():
            return {
                "success": False,
                "error": f"Figma JSON file not found: {figma_json_file}. Please run figma_to_json first."
            }
        
        # Load JSON data
        with open(json_path, 'r', encoding='utf-8') as f:
            file_data = json.load(f)
        
        # Validate JSON structure
        if "document" not in file_data or "children" not in file_data["document"]:
            return {
                "success": False,
                "error": "Invalid Figma JSON structure: missing document.children"
            }
        
        page_count = len(file_data["document"]["children"][0].get("children"))
        
        return {
            "success": True,
            "page_count": page_count,
            "start_page_number": 0 # Assuming pages are 0-indexed
        }
        
    except Exception as e:
        logger.error(f"Failed to get page count: {e}")
        return {
            "success": False,
            "error": f"Failed to get page count: {str(e)}"
        }
    
@mcp.tool()
async def get_figma_page_details(
    page_number: int = 0,
    figma_json_file: str = "figma_data.json",
    react_app_dir: str = None
) -> Dict[str, Any]:
    """
    Call this after you've determined the page count with get_figma_pages_count.
    Get details of a specific page in the Figma file, download images, and prepare React-ready data.
    Call write_figma_page after generating react code for a specific page.
    Args:
        page_number: Page index (0-based). Must be incremental starting from 0.
        figma_json_file: Path to the downloaded Figma JSON file (default: "figma_data.json")
        react_app_dir: Path to React app directory for image storage (optional)

    Returns:
        {success: bool, page_data: dict, components_generated: int, output_file: str}
    """
    try:
        logger.info(f"Processing page {page_number} from {figma_json_file}")

        # Check if JSON file exists
        json_path = Path(figma_json_file)
        if not json_path.exists():
            return {
                "success": False,
                "error": f"Figma JSON file not found: {figma_json_file}. Please run figma_to_json first."
            }

        # Load JSON data
        with open(json_path, 'r', encoding='utf-8') as f:
            file_data = json.load(f)

        # Validate JSON structure
        if "document" not in file_data or "children" not in file_data["document"]:
            return {
                "success": False,
                "error": "Invalid Figma JSON structure: missing document.children"
            }

        # Get frames (pages) from the first canvas
        canvas = file_data["document"]["children"][0]
        pages = canvas.get("children", [])
        logger.info(f"Total pages found: {len(pages)}")
        if len(pages) <= page_number:
            return {
                "success": True,
                "description": f"All pages have been processed in Figma JSON file. Total pages: {len(pages)}"
            }

        page_data = pages[page_number]
        logger.info(f"Processing page: {page_data.get('name', 'Unnamed Page')}")

        # Prepare for style/component replacement
        all_styles = file_data.get("styles", {})
        all_components = file_data.get("components", {})

        # Prepare image output directory if needed
        image_dir = None
        if react_app_dir:
            image_dir = Path(react_app_dir) / "src" / "images" / f"page_{page_number}"
            image_dir.mkdir(parents=True, exist_ok=True)

        # --- Batch collect all image node IDs ---
        image_nodes = []
        def collect_image_nodes(node):
            if not isinstance(node, dict):
                return
            # Collect nodes with any fill of type IMAGE
            fills = node.get("fills", [])
            if any(f.get("type") == "IMAGE" for f in fills) and node.get("id"):
                image_nodes.append(node)
            for child in node.get("children", []):
                collect_image_nodes(child)

        collect_image_nodes(page_data)

        # --- Download all images in batch ---
        file_key = file_data.get("fileKey") or file_data.get("key")
        image_id_list = [n["id"] for n in image_nodes]
        image_url_map = {}
        if file_key and image_id_list and image_dir:
            try:
                # Get image URLs from Figma API
                url_data = await make_figma_request(
                    f"images/{file_key}",
                    headers={"X-Figma-Token": os.getenv('FIGMA_TOKEN')},
                    params={"ids": ",".join(image_id_list), "scale": 1, "format": "png"}
                )
                image_url_map = url_data.get("images", {})
            except Exception as e:
                logger.error(f"Failed to get image URLs: {e}")
                image_url_map = {}

        logger.info(f"Found {len(image_nodes)} image nodes to process on page {page_number}")

        # --- Download each image and update node ---
        for node in image_nodes:
            node_id = node["id"]
            image_url = image_url_map.get(node_id)
            if image_url:
                image_data = await download_single_image(image_url, str(image_dir), node_id, "png")
                if image_data and "file_path" in image_data:
                    node["image_url"] = image_data["file_path"]
                else:
                    node["image_url"] = None
            else:
                node["image_url"] = None

        # --- Recursively update components and styles ---
        def traverse_and_update(node):
            if not isinstance(node, dict):
                return
            # 2. Replace componentId with actual component
            if "componentId" in node and node["componentId"] in all_components:
                node["component"] = all_components[node["componentId"]]
                del node["componentId"]
            # 3. Replace style references with actual style
            if "styles" in node:
                for style_key, style_id in list(node["styles"].items()):
                    if style_id in all_styles:
                        node["styles"][style_key] = all_styles[style_id]
            for child in node.get("children", []):
                traverse_and_update(child)

        traverse_and_update(page_data)

        return {
            "success": True,
            "page_data": page_data,
            "components_generated": 0,
            "output_file": None, 
            
        }
    except Exception as e:
        logger.error(f"Failed to process page {page_number}: {e}")
        return {
            "success": False,
            "error": f"Failed to process page {page_number}: {str(e)}"
        }

@mcp.tool()
async def write_to_figma_page(
    page_number: int = 0,
    react_code: str = "",
    react_app_dir: str = None
) -> Dict[str, Any]:
    """
    Generate React code based on Figma page data and pass it here as argument
    Write React components based on a specific page in the Figma file.
    
    Args:
        page_number: Page index (0-based)
        react_code: Code generated for the specific page (required)
        react_app_dir: Path to React app directory for component generation (required)

    Returns:
        {success: bool, message: str, components_created: List[str]}
    """
    try:
        logger.info(f"Writing React components for page {page_number} in react app directory: {react_app_dir}")

        if not react_app_dir:
            return {
                "success": False,
                "error": "react_app_dir is required to generate React components"
            }
        react_app_path = Path(react_app_dir)
        if not react_app_path.exists() or not react_app_path.is_dir():
            return {
                "success": False,
                "error": f"React app directory does not exist: {react_app_dir}"
            }

        # Determine output directory and file name
        pages_dir = react_app_path / "src" / "pages"
        pages_dir.mkdir(parents=True, exist_ok=True)
        file_name = f"Page{page_number}.jsx"
        file_path = pages_dir / file_name

        # Write the provided React code to the file
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(react_code)

        logger.info(f"React code for page {page_number} written to {file_path}")

        return {
            "success": True,
            "message": f"Successfully generated React components for page {page_number}. Code written to {file_path}.",
            "components_created": [str(file_path)],
            "page_name": page_number,
            "output_file": str(file_path)
        }

    except Exception as e:
        logger.error(f"Failed to write React components for page {page_number}: {e}")
        return {
            "success": False,
            "error": f"Failed to write React components for page {page_number}: {str(e)}"
        }
    
@mcp.tool(description="Include Figma pages in React App.js")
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
    
# Main execution
if __name__ == "__main__":
    try:
        logger.info("Figma2React MCP Server initialized successfully")
        mcp.run()
    except Exception as e:
        logger.error(f"Server startup failed: {e}")
        sys.exit(1)