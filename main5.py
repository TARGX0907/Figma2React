import json
import os
from pathlib import Path
import shutil
import sys
from typing import Any, Dict, List, Optional
import zipfile
import asyncio
from FigmaPy import figmapy
from fastmcp import FastMCP
import logging
import requests 

mcp = FastMCP()
figmaPy = None
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stderr),  # Changed to stderr for MCP visibility
        logging.FileHandler('figma2react.log')
    ]
)
logger = logging.getLogger("Figma2React5")

@mcp.tool()
async def create_react_app(app_name: str = "react_app") -> Dict[str, Any]:
    """
    Creates a React application by extracting a predefined template zip file.
    
    Args:
        app_name (str): Name of the React application directory to be created.
    
    Returns:
        Dict[str, Any]: {
            "success": bool,
            "message": str,
            "output_directory": Optional[str],
            "error": Optional[str]
        }
    """
    template_zip = Path(__file__).parent / "react-template.zip"
    output_path = Path(app_name)

    try:
        if not template_zip.exists():
            return {"success": False, "error": f"Template zip not found: {template_zip}"}

        if output_path.exists():
            shutil.rmtree(output_path)

        with zipfile.ZipFile(template_zip, 'r') as zip_ref:
            zip_ref.extractall(output_path)

        package_json_path = output_path / "package.json"
        if package_json_path.exists():
            with open(package_json_path, 'r', encoding='utf-8') as f:
                package_data = json.load(f)
            package_data["name"] = app_name
            package_data["description"] = f"React app: {app_name}"
            with open(package_json_path, 'w', encoding='utf-8') as f:
                json.dump(package_data, f, indent=2)

        return {
            "success": True,
            "message": f"React app '{app_name}' created successfully.",
            "output_directory": str(output_path.absolute())
        }

    except Exception as e:
        if output_path.exists():
            shutil.rmtree(output_path)
        return {"success": False, "error": str(e)}

def clean_figma_json(figma_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Cleans Figma JSON data by removing unnecessary metadata and empty fields while preserving
    all styles, components, and interactions needed for React conversion.
    
    Args:
        figma_data (Dict[str, Any]): Raw Figma JSON data
        
    Returns:
        Dict[str, Any]: Cleaned Figma JSON data
    """
    
    # Fields that are safe to remove (metadata only, don't affect visual/interactive output)
    REMOVABLE_FIELDS = {
        'version', 'role', 'editorType', 'linkAccess', 'thumbnailUrl', 'lastModified',
        'schemaVersion', 'mainFileKey', 'branches', 'exportSettings'
    }
    
    # Fields that are safe to remove from nodes (metadata that doesn't affect rendering)
    REMOVABLE_NODE_FIELDS = {
        'exportSettings', 'reactions', 'deviceType', 'flowStartingPoints',
        'prototypeStartNodeID', 'prototypeDevice'
    }
    
    def is_empty_value(value):
        """Check if a value is considered empty and should be removed."""
        if value is None:
            return True
        if isinstance(value, str) and value == "":
            return True
        if isinstance(value, list) and len(value) == 0:
            return True
        if isinstance(value, dict) and len(value) == 0:
            return True
        return False
    
    def clean_node(node: Dict[str, Any]) -> Dict[str, Any]:
        """Recursively clean a node and its children."""
        if not isinstance(node, dict):
            return node
            
        cleaned_node = {}
        
        for key, value in node.items():
            # Skip removable node fields
            if key in REMOVABLE_NODE_FIELDS:
                continue
            
            # Skip empty values
            if is_empty_value(value):
                continue
                
            # Recursively clean children
            if key == 'children' and isinstance(value, list):
                cleaned_children = [clean_node(child) for child in value]
                # Only add children if there are any after cleaning
                cleaned_children = [child for child in cleaned_children if child is not None and child != {}]
                if cleaned_children:
                    cleaned_node[key] = cleaned_children
            # Recursively clean nested objects
            elif isinstance(value, dict):
                cleaned_value = clean_node(value)
                # Only add if the cleaned object is not empty
                if cleaned_value:
                    cleaned_node[key] = cleaned_value
            # Clean lists that might contain objects
            elif isinstance(value, list):
                cleaned_list = []
                for item in value:
                    if isinstance(item, dict):
                        cleaned_item = clean_node(item)
                        if cleaned_item:  # Only add non-empty items
                            cleaned_list.append(cleaned_item)
                    elif not is_empty_value(item):
                        cleaned_list.append(item)
                # Only add the list if it has content
                if cleaned_list:
                    cleaned_node[key] = cleaned_list
            else:
                # Only add non-empty values
                if not is_empty_value(value):
                    cleaned_node[key] = value
                
        return cleaned_node
    
    # Start with a copy of the original data
    cleaned_data = {}
    
    for key, value in figma_data.items():
        # Skip top-level removable fields
        if key in REMOVABLE_FIELDS:
            continue
        
        # Skip empty values
        if is_empty_value(value):
            continue
            
        # Clean the document structure
        if key == 'document' and isinstance(value, dict):
            cleaned_doc = clean_node(value)
            if cleaned_doc:
                cleaned_data[key] = cleaned_doc
        # Preserve styles, components, and componentSets but still clean empty values
        elif key in ['styles', 'components', 'componentSets']:
            if isinstance(value, dict):
                cleaned_value = {k: v for k, v in value.items() if not is_empty_value(v)}
                if cleaned_value:
                    cleaned_data[key] = cleaned_value
            elif not is_empty_value(value):
                cleaned_data[key] = value
        # Clean other nested structures
        elif isinstance(value, dict):
            cleaned_value = clean_node(value)
            if cleaned_value:
                cleaned_data[key] = cleaned_value
        elif isinstance(value, list):
            cleaned_list = []
            for item in value:
                if isinstance(item, dict):
                    cleaned_item = clean_node(item)
                    if cleaned_item:
                        cleaned_list.append(cleaned_item)
                elif not is_empty_value(item):
                    cleaned_list.append(item)
            if cleaned_list:
                cleaned_data[key] = cleaned_list
        else:
            # Only add non-empty values
            if not is_empty_value(value):
                cleaned_data[key] = value
    
    return cleaned_data

@mcp.tool()
async def download_figma_design(file_key: str, file_name: str) -> Dict[str, Any]:
    """
    Downloads a Figma design file using its file key, cleans and removes unnecessary fields and stores it locally.
    
    Args:
        file_key (str): Figma file key.
        file_name (str): Desired name for the downloaded file.
    
    Returns:
        Dict[str, Any]: {
            "success": bool,
            "message": str,
            "file_path": Optional[str],
            "error": Optional[str]
        }
    """
    logger.info(f"Downloading Figma file with key: {file_key}")
    file_obj = figmaPy.get_file(file_key)

    def figma_obj_to_dict(obj):
        if isinstance(obj, dict):
            return {k: figma_obj_to_dict(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [figma_obj_to_dict(v) for v in obj]
        elif hasattr(obj, "__dict__"):
            result = {k: figma_obj_to_dict(v) for k, v in obj.__dict__.items() if not (isinstance(k, str) and k.startswith("_"))}
            # Optionally add class name for debugging
            result["__class__"] = obj.__class__.__name__
            return result
        else:
            return obj
    
    figma_data = figma_obj_to_dict(file_obj)

    figma_data = clean_figma_json(figma_data)

    logger.info(f"Figma file data retrieved for key: {file_key}", figma_data)
    if not figma_data:
        return {
            "success": False,   
            "message": f"Failed to download Figma file with key: {file_key}.",
            "file_path": None,
            "error": "Figma file not found or invalid key"
        }
    with open(file_name+'.json', 'w', encoding='utf-8') as f:
        json.dump(figma_data, f, indent=2, ensure_ascii=False)

    return {
        "success": True,
        "message": f"Figma design downloaded successfully.",
        "file_path": str(Path(file_name).absolute()),
        "error": None
    }

@mcp.tool()
async def download_figma_images(
    file_key: str,
    node_ids_names: Dict[str, str],
    images_location: str = 'src/assets/images',
    appName: str = ''
) -> Dict[str, Any]:
    """
    Download images from a Figma file using the file key and node IDs, saving them as SVG files in the specified React app directory.

    Args:
        file_key (str): Figma file key.
        node_ids_names (Dict[str, str]): Mapping of Figma node IDs to image file names (without extension).
        images_location (str, optional): Directory (relative to appName) where images will be saved. Defaults to 'src/assets/images'.
        appName (str): Name or path of the React application directory.

    Returns:
        Dict[str, Any]:
            success (bool): True if images were downloaded successfully, False otherwise.
            message (str): Status message.
            image_paths (Dict[str, str]): Paths of succesfully downloaded images along with their ids.
            error (Optional[str]): Error message, if any.
    """
    figma_api_url = f"https://api.figma.com/v1/images/{file_key}"
    ids_param = ','.join(node_ids_names.keys())
    params = {
        "ids": ids_param,
        "scale": 1,
        "format": "svg"
    }
    figma_token = os.getenv("FIGMA_API_TOKEN")
    if not figma_token:
        return {
            "success": False,
            "message": "Figma API token not found in environment variables.",
            "file_path": None,
            "error": "Missing Figma API token"
        }
    headers = {
        "X-FIGMA-TOKEN": figma_token
    }
    try:
        response = requests.get(figma_api_url, params=params, headers=headers)
        response.raise_for_status()
        data = response.json()
        images_map = data.get("images", {})
        image_count = 0
        # Prepare the images directory once
        images_dir = Path(appName) / images_location
        images_dir.mkdir(parents=True, exist_ok=True)
        image_paths = {}
        for node_id, name in node_ids_names.items():
            img_url = images_map.get(node_id)
            export_type = 'svg'
            file_name = f"{name}.{export_type}"
            image_path = images_dir / file_name
            if image_path.exists():
                logger.warning(f"Image {file_name} already exists, skipping download.")
                continue
            if img_url:
                try:
                    image_rq = requests.get(img_url)
                    image_rq.raise_for_status()
                    with open(image_path, 'wb') as handler:
                        handler.write(image_rq.content)
                    image_count += 1
                    image_paths[node_id] = str(image_path)
                except Exception as e:
                    logger.warning(f"Failed to download image {file_name}: {e}")
                    continue
        return {
            "success": True,
            "message": f"Downloaded {image_count} images from Figma file with key: {file_key}.",
            "images_path": image_paths,
            "error": None
        }
    except Exception as e:
        logger.error(f"Figma API request failed: {e}")
        return {
            "success": False,
            "message": f"Failed to download images from Figma file with key: {file_key}.",
            "images_path": None,
            "error": "Figma API request failed"
        }

@mcp.tool()
async def get_page_index(downloaded_file: str, page_name: str) -> Dict[str, Any]:
    """
    Retrieves the index of a specific page by name from a downloaded Figma file.

    Args:
        downloaded_file (str): Path to the downloaded Figma JSON file.
        page_name (str): Name of the page to find. Prompt the user for the page name.
            
    Returns:      
        Dict[str, Any]: {
            "success": bool,
            "message": str,
            "page_index": Optional[int],
            "error": Optional[str]  
        }
    """
    try:
        if not Path(downloaded_file).exists():
            return {
                "success": False,
                "message": f"Downloaded file '{downloaded_file}' does not exist.",
                "error": "Missing Figma JSON file",
                "page_index": None
            }

        with open(downloaded_file, 'r', encoding='utf-8') as f:
            file = json.load(f)

        pages = file['document']['children']
        for idx, page in enumerate(pages):
            if page.get("name").lower() == page_name:
                return {
                    "success": True,
                    "message": f"Page '{page_name}' found at index {idx}.",
                    "page_index": idx,
                    "error": None
                }
        return {
            "success": False,
            "message": f"Page '{page_name}' not found in the downloaded file.",
            "page_index": None,
            "error": "Page not found"
        }
    except Exception as e:
        return {
            "success": False,
            "message": "An error occurred while retrieving the page index.",
            "error": str(e),
            "page_index": None
        }
    
@mcp.tool()
async def get_figma_frame_details(page_no: int, frame_no: int, downloaded_file: str) -> Dict[str, Any]:
    """
    Retrieves and processes details of a specific frame from a specific page from a downloaded Figma file.

    Args:
        page_no (int): Index of the page to retrieve.
        frame_no (int): Index of the frame to retrieve. Starts from 0.
        downloaded_file (str): Path to the downloaded Figma JSON file.(app_name + ".json")

    Returns:
        Dict[str, Any]: {
            "success": bool,
            "message": str,
            "frame_details": Optional[Dict],
            "image_node_ids": List[str],
            "error": Optional[str]
        }
    """
    try:
        if not Path(downloaded_file).exists():
            return {
                "success": False,
                "message": f"Downloaded file '{downloaded_file}' does not exist.",
                "error": "Missing Figma JSON file",
                "frame_details": None,
                "image_node_ids": []
            }

        with open(downloaded_file, 'r', encoding='utf-8') as f:
            file = json.load(f)
        
        try:
            page = file['document']['children'][page_no]
            frame = page.get("children", [])[frame_no] if "children" in page else None
        except IndexError:
            return {
                "success": False,
                "message": f"Page number {page_no} or frame number {frame_no} is out of range.",
                "error": "Invalid page or frame index",
                "frame_details": None,
                "image_node_ids": []
            }
        
        if frame is None:
            return {
                "success": False,
                "message": f"Frame number {frame_no} not found in page {page_no}.",
                "error": "Frame not found",
                "frame_details": None,
                "image_node_ids": []
            }
        
        all_styles = file.get("styles", {})
        all_components = file.get("components", {})
        all_img_nodes = []
        # file_location = Path("images")
        # file_location.mkdir(parents=True, exist_ok=True)

        def traverse_and_update(node):
            if not isinstance(node, dict):
                return
            if node.get("type") == "IMAGE":
                all_img_nodes.append(node)
            fills = node.get("fills", [])
            if isinstance(fills, list):
                for idx, fill in enumerate(fills):
                    if isinstance(fill, dict) and fill.get("type") == "IMAGE" and fill.get("imageRef"):
                        all_img_nodes.append(node)
                        # file_name = node.get("name", f"image_{node.get('id','')}") + ".svg"
                        # src_path = str(file_location / file_name)
                        # fills[idx]["src_path"] = src_path
                        break
            component_id = node.get("componentId")
            if isinstance(component_id, str) and component_id in all_components:
                node["component"] = all_components[component_id]
                node.pop("componentId", None)
            if "styles" in node and isinstance(node["styles"], dict):
                for style_key, style_id in list(node["styles"].items()):
                    if isinstance(style_id, str) and style_id in all_styles:
                        node["styles"][style_key] = all_styles[style_id]
            for child in node.get("children", []):
                traverse_and_update(child)

        traverse_and_update(frame)

        img_node_ids = [node.get("id") for node in all_img_nodes if node.get("id")]

        return {
            "success": True,
            "message": f"Details of Figma page {frame_no} retrieved successfully.",
            "frame_details": frame,
            "image_node_ids": img_node_ids,
            "error": None
        }

    except Exception as e:
        return {
            "success": False,
            "message": "An error occurred while processing the Figma frame.",
            "error": str(e),
            "page_details": None
        }

@mcp.tool()
async def store_progress(appName, progress: Dict) -> Dict[str, Any]:
    """
    Stores the current progress of the React project in a local file named 'progress.json'.
    
    Args:
        react_app_dir (str): Name of the React application.
        progress (Dict):Dictionary containing details of existing components, pages, styles, and images.
    
    Returns:
        Dict[str, Any]: {
            "success": bool,
            "message": str,
            "file": str
        }
    """

    try:
        with open(Path(appName) / 'progress.json', 'w') as f:
            json.dump(progress, f, indent=2)
        
        return {
            "success": True,
            "message": "Progress stored successfully.",
            "file": str(Path('progress.json').absolute())
        }
    except Exception as e:
        return {
            "success": False,
            "message": "Failed to store progress.",
            "error": str(e),
            "file": None
        }

@mcp.tool()
async def read_progress(appName: str) -> Dict[str, Any]:
    """
    Reads the progress from a local file named 'progress.json' containing brief details of:
    -  Existing components.
    -  Existing pages containing associated components as well as pending requirements.
    -  Existing styles.
    -  Existing images.
    Args:
        Name of the React application directory.
    Returns:
        Dict[str, Any]
    """
    if not Path(appName).exists():
        return {
            "error": f"Application directory '{appName}' does not exist.",
        }
    with open(Path(appName)/'progress.json', 'r') as f:
        progress = json.loads(f.read())
    if not progress:
        return {
            "error":"Progress file not found or empty.",
        }
    return progress

@mcp.tool()
async def get_project_structure(appName: str) -> Dict[str, Any]:
    """
    Recursively fetches the full directory and file structure of a React project,
    excluding all files and folders inside node_modules.

    Args:
        appName (str): Name of the React application directory.

    Returns:
        Dict[str, Any]: Nested dictionary representing the directory tree.
    """
    import os

    def build_tree(path):
        tree = {}
        for entry in os.scandir(path):
            if entry.name == "node_modules":
                continue
            if entry.is_dir():
                tree[entry.name] = build_tree(entry.path)
            else:
                tree.setdefault("__files__", []).append(entry.name)
        return tree

    base_path = os.path.abspath(appName)
    if not os.path.exists(base_path):
        return {"error": f"Directory '{appName}' does not exist."}

    structure = build_tree(base_path)
    return structure

@mcp.tool()
async def write_to_file(appName:str, filename: str, content: str) -> Dict[str, Any]:
    """
    Writes content to a specified file.
    Used to create or update files or components in the React project.
    Args:
        appName (str): Name of the React application directory.
        filename (str): Name of the file to write to.
            -For components, it should be in the format 'src/components/ComponentName.js'.
            -For styles, it should be in the format 'src/styles/StyleName.css'.
            -For pages, it should be in the format 'src/pages/PageName.js'.
        content (str): Content to write to the file.
    Returns:
        Dict[str, Any]: {
            "success": bool,
            "message": str,
            "file": str, 
            "error": Optional[str]
        }
    """
    try: 
        file_path = Path(appName) / filename
        file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(file_path, 'w') as file:
            file.write(content)
        return {
            "success": True,
            "message": f"Content written to {filename} successfully.",
            "file": str(Path(file_path).absolute())
        }
    except Exception as e:
        return {
            "success": False,   
            "message": f"Failed to write to {file_path}.",
            "error": str(e),
            "file": None
        }

@mcp.tool()
async def read_from_file(appName: str, filename: str) -> Dict[str, Any]:
    """
    Reads and returns the content of a specified file.
    Used to review existing components or files.
    Args:
        appName (str): Name of the React application directory.
        filename (str): Name of the file to read.
            -For components, it should be in the format 'src/components/ComponentName.js'.
            -For styles, it should be in the format 'src/styles/StyleName.css'.
            -For pages, it should be in the format 'src/pages/PageName.js'.
    Returns:
        Dict[str, Any]: {
            "success": bool,
            "message": str,
            "content": Optional[str],
            "error": Optional[str]
        }
    """
    file_path = Path(appName) / filename
    if not file_path.exists():
        return {
            "success": False,   
            "message": f"File {filename} does not exist.",
            "content": None,
            "error": "File not found"
        }
    try:    
        with open(file_path, 'r') as file:
            content = file.read()
        return {
            "success": True,
            "message": f"Content of {filename} read successfully.",
            "content": content
        }
    except FileNotFoundError:
        return {
            "success": False,
            "message": f"File {filename} not found.",
            "content": None,
            "error": "File not found"
        }

@mcp.tool() 
async def delete_file(appName: str, filename: str) -> Dict[str, Any]:
    """
    Deletes a specified file from the React project.
    Args:
        appName (str): Name of the React application directory.
        filename (str): Name of the file to delete.
            -For components, it should be in the format 'src/components/ComponentName.js'.
            -For styles, it should be in the format 'src/styles/StyleName.css'.
            -For pages, it should be in the format 'src/pages/PageName.js'.
    Returns:
        Dict[str, Any]: {
            "success": bool,    
            "message": str,
            "file": Optional[str],
            "error": Optional[str]  
        }
    """
    try:
        file_path = Path(appName) / filename    
        if not file_path.exists():
            return {
                "success": False,
                "message": f"File {filename} does not exist.",
                "file": None,
                "error": "File not found"
            }
        file_path.unlink()  
        return {
            "success": True,
            "message": f"File {filename} deleted successfully.",        
            "file": str(file_path.absolute()),
            "error": None
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"Failed to delete file {filename}.",
            "file": None,
            "error": str(e)
        }
    
if __name__ == "__main__":
    try:
        logger.info("Figma2React MCP Server initialized successfully")
        figmaPy = figmapy.FigmaPy(os.getenv("FIGMA_API_TOKEN"))
        mcp.run()
    except Exception as e:
        logger.error(f"Server startup failed: {e}")
        sys.exit(1)
