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
import base64
import io
from PIL import Image
import numpy as np
try:
    from sentence_transformers import SentenceTransformer
    import torch
    EMBEDDINGS_AVAILABLE = True
except ImportError:
    EMBEDDINGS_AVAILABLE = False
    print("Warning: sentence-transformers not installed. Embedding features disabled.")

mcp = FastMCP()

# Initialize embedding models globally (loaded once)
text_embedding_model = None
visual_embedding_model = None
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
    
    # Fields that should be preserved even if they have "falsy" values (but not null/undefined)
    PRESERVE_FALSY_FIELDS = {
        'visible', 'locked', 'opacity', 'rotation', 'preserveRatio', 'clipsContent'
    }
    
    def is_empty_value(value, field_name=None):
        """Check if a value is considered empty and should be removed."""
        if value is None:
            return True
        if isinstance(value, str) and value == "":
            return True
        if isinstance(value, list) and len(value) == 0:
            return True
        if isinstance(value, dict) and len(value) == 0:
            return True
        
        # Preserve falsy values for specific fields (false, 0, etc.)
        if field_name in PRESERVE_FALSY_FIELDS:
            return False
            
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
            
            # Skip empty values (but consider field-specific rules)
            if is_empty_value(value, key):
                continue
                
            # Recursively clean children
            if key == 'children' and isinstance(value, list):
                cleaned_children = [clean_node(child) for child in value]
                cleaned_children = [child for child in cleaned_children if child is not None and child != {}]
                if cleaned_children:
                    cleaned_node[key] = cleaned_children
            # Recursively clean nested objects
            elif isinstance(value, dict):
                cleaned_value = clean_node(value)
                if cleaned_value:  # Only keep non-empty objects
                    cleaned_node[key] = cleaned_value
            # Clean lists that might contain objects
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
                    cleaned_node[key] = cleaned_list
            else:
                # Add non-empty values
                if not is_empty_value(value, key):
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
        # For styles, components, and componentSets - be more selective
        elif key in ['styles', 'components', 'componentSets']:
            if isinstance(value, dict):
                # Only preserve entries that have actual content
                cleaned_value = {}
                for k, v in value.items():
                    if v is not None and v != {} and v != []:
                        if isinstance(v, dict):
                            cleaned_nested = clean_node(v)
                            if cleaned_nested:
                                cleaned_value[k] = cleaned_nested
                        else:
                            cleaned_value[k] = v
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
            if page.get("name") == page_name:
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
async def get_frames_order(downloaded_file: str, page_no: int, order_by: str = "flow") -> Dict[str, Any]:
    """
    Retrieves the order of frames based on flow/interactions or position.
    
    Args:
        downloaded_file (str): Path to the downloaded Figma JSON file.
        page_no (int): Index of the page to retrieve frames from.
        order_by (str): "flow" for interaction-based order, "position" for spatial order
        
    Returns:
        Dict[str, Any]: {
            "success": bool,
            "message": str,
            "frames_order": List[Dict], # [{index, id, name, order}]
            "total_frames": int,
            "error": Optional[str]
        }
    """
    try:
        if not Path(downloaded_file).exists():
            return {
                "success": False,
                "message": f"Downloaded file '{downloaded_file}' does not exist.",
                "error": "Missing Figma JSON file",
                "frames_order": [],
                "total_frames": 0
            }

        with open(downloaded_file, 'r', encoding='utf-8') as f:
            file = json.load(f)
        
        try:
            page = file['document']['children'][page_no]
        except IndexError:
            return {
                "success": False,
                "message": f"Page number {page_no} is out of range.",
                "error": "Invalid page index",
                "frames_order": [],
                "total_frames": 0
            }
        
        if "children" not in page:
            return {
                "success": True,
                "message": f"Page {page_no} has no frames.",
                "frames_order": [],
                "total_frames": 0
            }
        
        frames = []
        frame_id_to_info = {}
        
        # Collect all frames and extract their interaction data
        for idx, child in enumerate(page["children"]):
            if child.get("type") == "FRAME":
                absolute_bounding_box = child.get("absoluteBoundingBox", {})
                frame_info = {
                    "index": idx,
                    "id": child.get("id"),
                    "name": child.get("name", f"Frame {idx}"),
                    "x": absolute_bounding_box.get("x", 0),
                    "y": absolute_bounding_box.get("y", 0),
                    "interactions": []
                }
                
                # Extract interactions from this frame and its children
                _extract_interactions(child, frame_info["interactions"])
                
                frames.append(frame_info)
                frame_id_to_info[frame_info["id"]] = frame_info
        
        # Since interaction data IS available in this JSON export format,
        # we can use actual prototype flows for ordering
        if order_by == "flow":
            # Check if any frames have interaction data
            has_interactions = any(frame["interactions"] for frame in frames)
            if has_interactions:
                ordered_frames = _order_frames_by_flow(frames, frame_id_to_info)
            else:
                # No interaction data available, fall back to position-based ordering
                ordered_frames = _order_frames_by_position(frames)
                # Update the user message to explain why we fell back
                order_by = "position (no interactions found)"
        else:
            ordered_frames = _order_frames_by_position(frames)
        
        # Clean up and add order numbers (remove interactions from response)
        for order, frame in enumerate(ordered_frames):
            frame["order"] = order + 1
            # Remove temporary fields including interactions
            if "x" in frame:
                del frame["x"]
            if "y" in frame:
                del frame["y"]
            if "interactions" in frame:
                del frame["interactions"]
        
        return {
            "success": True,
            "message": f"Retrieved {len(ordered_frames)} frames from page {page_no} ordered by {order_by}.",
            "frames_order": ordered_frames,
            "total_frames": len(ordered_frames),
            "error": None
        }

    except Exception as e:
        return {
            "success": False,
            "message": "An error occurred while retrieving frames order.",
            "error": str(e),
            "frames_order": [],
            "total_frames": 0
        }

def _extract_interactions(node: Dict[str, Any], interactions_list: List[Dict]) -> None:
    """Recursively extract all interactions from a node and its children."""
    if not isinstance(node, dict):
        return
    
    # Check if this node has interactions
    if "interactions" in node and isinstance(node["interactions"], list):
        for interaction in node["interactions"]:
            if isinstance(interaction, dict) and "actions" in interaction:
                for action in interaction["actions"]:
                    if isinstance(action, dict) and "destinationId" in action:
                        # Extract interaction details
                        interaction_info = {
                            "target_id": action["destinationId"],
                            "trigger": interaction.get("trigger", {}).get("type", "unknown") if "trigger" in interaction else "unknown",
                            "transition": action.get("transition", {}).get("type", "instant") if "transition" in action else "instant",
                            "action_type": action.get("type", "unknown")
                        }
                        interactions_list.append(interaction_info)
    
    # Recursively check children
    if "children" in node and isinstance(node["children"], list):
        for child in node["children"]:
            _extract_interactions(child, interactions_list)

def _order_frames_by_flow(frames: List[Dict], frame_id_to_info: Dict[str, Dict]) -> List[Dict]:
    """Order frames based on prototype flow interactions."""
    
    # Find frames with no incoming connections as potential starting points
    starting_frames = []
    for frame in frames:
        if not _has_incoming_connections(frame, frames):
            starting_frames.append(frame)
    
    # If no clear starting points found or no interactions exist, use position-based fallback
    if not starting_frames or not any(frame["interactions"] for frame in frames):
        return _order_frames_by_position(frames)
    
    ordered = []
    visited = set()
    
    # Process each starting point and its flow
    for start_frame in starting_frames:
        if start_frame["id"] not in visited:
            _traverse_flow(start_frame, frame_id_to_info, ordered, visited)
    
    # Add any remaining unvisited frames at the end
    for frame in frames:
        if frame["id"] not in visited:
            ordered.append(frame)
            visited.add(frame["id"])
    
    return ordered

def _has_incoming_connections(target_frame: Dict, all_frames: List[Dict]) -> bool:
    """Check if a frame has any incoming connections from other frames."""
    target_id = target_frame["id"]
    for frame in all_frames:
        for interaction in frame["interactions"]:
            if interaction["target_id"] == target_id:
                return True
    return False

def _traverse_flow(current_frame: Dict, frame_id_to_info: Dict[str, Dict], 
                   ordered: List[Dict], visited: set) -> None:
    """Recursively traverse the flow starting from current frame."""
    if current_frame["id"] in visited:
        return
    
    ordered.append(current_frame)
    visited.add(current_frame["id"])
    
    # Follow interactions to next frames
    for interaction in current_frame["interactions"]:
        target_id = interaction["target_id"]
        if target_id in frame_id_to_info and target_id not in visited:
            next_frame = frame_id_to_info[target_id]
            _traverse_flow(next_frame, frame_id_to_info, ordered, visited)

def _order_frames_by_position(frames: List[Dict]) -> List[Dict]:
    """Fallback: Order frames by spatial position (top-to-bottom, left-to-right)."""
    def sort_key(frame):
        y_tolerance = 50  # Group frames within 50px vertically
        y_group = int(frame["y"] / y_tolerance)
        return (y_group, frame["x"])
    
    return sorted(frames, key=sort_key)
    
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
    
def download_figma_frame_image_as_data(file_key: str, frame_id: str, format: str = "png") -> Dict[str, Any]:
    """
    Download Figma frame image and return as base64 data
    
    Returns:
        Dict containing:
        - success: bool
        - image_data: base64 encoded image string
        - image_format: format (png, jpg, svg)
        - width: image width
        - height: image height
        - data_url: ready-to-use data URL
    """
    try:
        # Get Figma API token and set up headers
        figma_token = os.getenv("FIGMA_API_TOKEN")
        if not figma_token:
            return {
                "success": False,
                "error": "Figma API token not found in environment variables",
                "image_data": None
            }
        
        headers = {
            "X-FIGMA-TOKEN": figma_token
        }
        
        # Use Figma API to get image URL
        url = f"https://api.figma.com/v1/images/{file_key}"
        params = {
            "ids": frame_id,
            "format": format,
            "scale": 2
        }
        
        response = requests.get(url, headers=headers, params=params)
        image_data = response.json()
        
        # Download the actual image
        image_url = image_data["images"][frame_id]
        img_response = requests.get(image_url)
        
        # Convert to base64
        image_bytes = img_response.content
        base64_image = base64.b64encode(image_bytes).decode('utf-8')
        
        # Get image dimensions if PNG/JPG
        if format in ["png", "jpg"]:
            img = Image.open(io.BytesIO(image_bytes))
            width, height = img.size
        else:
            width = height = None
        
        # Create data URL
        mime_type = f"image/{format}"
        data_url = f"data:{mime_type};base64,{base64_image}"
        
        return {
            "success": True,
            "image_data": base64_image,
            "image_format": format,
            "width": width,
            "height": height,
            "data_url": data_url,
            "size_bytes": len(image_bytes),
            "frame_id": frame_id,
            "message": f"Frame image downloaded as {format} ({len(image_bytes)} bytes)"
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "image_data": None
        }

def extract_frame_text_features(frame_details: Dict[str, Any]) -> str:
    """
    Extract textual features from frame details for embedding
    """
    features = []
    
    # Basic frame info
    if frame_details.get("name"):
        features.append(f"Frame name: {frame_details['name']}")
    
    if frame_details.get("type"):
        features.append(f"Type: {frame_details['type']}")
    
    # Layout information
    if "absoluteBoundingBox" in frame_details:
        bbox = frame_details["absoluteBoundingBox"]
        features.append(f"Dimensions: {bbox.get('width', 0)}x{bbox.get('height', 0)}")
        features.append(f"Position: ({bbox.get('x', 0)}, {bbox.get('y', 0)})")
    
    # Extract component hierarchy and types
    def extract_component_info(node, depth=0):
        indent = "  " * depth
        node_info = []
        
        if isinstance(node, dict):
            node_type = node.get("type", "unknown")
            node_name = node.get("name", "unnamed")
            node_info.append(f"{indent}{node_type}: {node_name}")
            
            # Extract text content
            if node_type == "TEXT" and "characters" in node:
                node_info.append(f"{indent}Text content: {node['characters']}")
            
            # Extract style information
            if "fills" in node:
                fills = node["fills"]
                if isinstance(fills, list) and fills:
                    for fill in fills:
                        if isinstance(fill, dict) and fill.get("type") == "SOLID":
                            color = fill.get("color", {})
                            if color:
                                node_info.append(f"{indent}Color: rgba({color.get('r', 0):.2f}, {color.get('g', 0):.2f}, {color.get('b', 0):.2f}, {color.get('a', 1):.2f})")
            
            # Recursively process children
            if "children" in node and isinstance(node["children"], list):
                for child in node["children"]:
                    node_info.extend(extract_component_info(child, depth + 1))
        
        return node_info
    
    # Extract component hierarchy
    component_info = extract_component_info(frame_details)
    features.extend(component_info)
    
    # Extract interactions if present
    if "interactions" in frame_details:
        interactions = frame_details["interactions"]
        if isinstance(interactions, list):
            for i, interaction in enumerate(interactions):
                if isinstance(interaction, dict):
                    trigger = interaction.get("trigger", {}).get("type", "unknown")
                    features.append(f"Interaction {i+1}: {trigger}")
    
    return "\n".join(features)

def get_embedding_model(model_type: str = "text"):
    """
    Initialize and return embedding model
    """
    global text_embedding_model, visual_embedding_model
    
    if not EMBEDDINGS_AVAILABLE:
        return None
    
    if model_type == "text":
        if text_embedding_model is None:
            try:
                # Use a lightweight but effective model
                text_embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
            except Exception as e:
                logger.error(f"Failed to load text embedding model: {e}")
                return None
        return text_embedding_model
    
    return None

@mcp.tool()
async def download_figma_frame_image_data(
    file_key: str, 
    frame_id: str, 
    format: str = "png"
) -> Dict[str, Any]:
    """Download Figma frame image and return as base64 data"""
    return download_figma_frame_image_as_data(file_key, frame_id, format)

def analyze_ui_patterns(embedding, text_features):
    """Analyze UI patterns from embedding vector and provide insights."""
    import numpy as np
    
    # Convert to numpy array for analysis
    emb_array = np.array(embedding)
    
    # Calculate basic statistics
    mean_activation = float(np.mean(emb_array))
    std_activation = float(np.std(emb_array))
    max_activation = float(np.max(emb_array))
    min_activation = float(np.min(emb_array))
    
    # Analyze dominant patterns based on embedding characteristics
    patterns = []
    
    # High positive values often indicate specific UI patterns
    high_activation_indices = np.where(emb_array > (mean_activation + std_activation))[0]
    if len(high_activation_indices) > 10:
        patterns.append("complex_layout")
    elif len(high_activation_indices) > 5:
        patterns.append("structured_content")
    else:
        patterns.append("simple_layout")
    
    # Analyze text features for UI type detection
    if "button" in text_features.lower():
        patterns.append("interactive_element")
    if "input" in text_features.lower() or "field" in text_features.lower():
        patterns.append("form_element")
    if "list" in text_features.lower() or "item" in text_features.lower():
        patterns.append("list_component")
    if "card" in text_features.lower() or "container" in text_features.lower():
        patterns.append("card_layout")
    if "header" in text_features.lower() or "title" in text_features.lower():
        patterns.append("header_section")
    if "footer" in text_features.lower():
        patterns.append("footer_section")
    
    # Determine likely component type
    component_confidence = {
        "Button": 0.3,
        "Card": 0.2,
        "Form": 0.2,
        "List": 0.1,
        "Layout": 0.2
    }
    
    # Adjust confidence based on patterns
    if "interactive_element" in patterns:
        component_confidence["Button"] += 0.4
    if "form_element" in patterns:
        component_confidence["Form"] += 0.4
    if "list_component" in patterns:
        component_confidence["List"] += 0.4
    if "card_layout" in patterns:
        component_confidence["Card"] += 0.3
    
    # Find most likely component
    likely_component = max(component_confidence, key=component_confidence.get)
    
    return {
        "patterns": patterns,
        "likely_component": likely_component,
        "component_confidence": component_confidence,
        "embedding_stats": {
            "mean": mean_activation,
            "std": std_activation,
            "max": max_activation,
            "min": min_activation,
            "dimensions": len(embedding)
        },
        "complexity_score": float(std_activation * len(high_activation_indices))
    }

@mcp.tool()
async def get_figma_frame_embedding(
    page_no: int, 
    frame_no: int, 
    downloaded_file: str,
    embedding_type: str = "text",
    include_image: bool = False,
    preserve_precision: bool = True
) -> Dict[str, Any]:
    """
    Generate vector embeddings from Figma frame details with optional precision preservation
    
    Args:
        page_no (int): Page index
        frame_no (int): Frame index  
        downloaded_file (str): Path to Figma JSON file
        embedding_type (str): "text" for text-based, "multimodal" for text+image
        include_image (bool): Whether to include image data in response
        preserve_precision (bool): Whether to include raw details alongside embeddings
        
    Returns:
        Dict containing:
        - success: bool
        - embedding: List[float] - the vector embedding for semantic analysis
        - embedding_dimension: int
        - text_features: str - extracted text features
        - frame_details: Dict - original frame details (if preserve_precision=True)
        - semantic_analysis: Dict - interpretation of embedding patterns
        - similar_patterns: List - identified UI patterns
        - image_data: Optional[Dict] - image data if requested
    """
    try:
        if not EMBEDDINGS_AVAILABLE:
            return {
                "success": False,
                "error": "Embedding libraries not available. Install with: uv add sentence-transformers torch",
                "embedding": None
            }
        
        # Get frame details first
        frame_result = await get_figma_frame_details(page_no, frame_no, downloaded_file)
        
        if not frame_result["success"]:
            return frame_result
        
        frame_details = frame_result["frame_details"]
        
        # Extract text features for embedding
        text_features = extract_frame_text_features(frame_details)
        
        # Generate text embedding
        model = get_embedding_model("text")
        if model is None:
            return {
                "success": False,
                "error": "Failed to load embedding model",
                "embedding": None
            }
        
        # Create embedding
        embedding = model.encode(text_features)
        embedding_list = embedding.tolist() if hasattr(embedding, 'tolist') else list(embedding)
        
        # Analyze embedding for UI patterns
        semantic_analysis = analyze_ui_patterns(embedding_list, text_features)
        
        result = {
            "success": True,
            "embedding": embedding_list,
            "embedding_dimension": len(embedding_list),
            "text_features": text_features,
            "semantic_analysis": semantic_analysis,
            "embedding_type": embedding_type,
            "model_used": "all-MiniLM-L6-v2"
        }
        
        # Include raw frame details for precision if requested
        if preserve_precision:
            result["frame_details"] = frame_details
            result["conversion_strategy"] = "hybrid_semantic_precise"
        else:
            result["conversion_strategy"] = "semantic_only"
        
        # Optionally include image data
        if include_image and "id" in frame_details:
            # Extract file key from downloaded file name or use existing logic
            file_key = extract_file_key_from_filename(downloaded_file)
            if file_key:
                image_data = download_figma_frame_image_as_data(file_key, frame_details["id"])
                result["image_data"] = image_data
        
        return result
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "embedding": None
        }

@mcp.tool()
async def compare_frame_embeddings(
    embedding1: List[float],
    embedding2: List[float],
    similarity_metric: str = "cosine"
) -> Dict[str, Any]:
    """
    Compare two frame embeddings and return similarity score
    
    Args:
        embedding1: First embedding vector
        embedding2: Second embedding vector  
        similarity_metric: "cosine", "euclidean", or "dot_product"
        
    Returns:
        Dict containing similarity score and analysis
    """
    try:
        if not EMBEDDINGS_AVAILABLE:
            return {
                "success": False,
                "error": "NumPy/embedding libraries not available"
            }
        
        vec1 = np.array(embedding1)
        vec2 = np.array(embedding2)
        
        if len(vec1) != len(vec2):
            return {
                "success": False,
                "error": f"Embedding dimensions don't match: {len(vec1)} vs {len(vec2)}"
            }
        
        if similarity_metric == "cosine":
            # Cosine similarity
            dot_product = np.dot(vec1, vec2)
            norm1 = np.linalg.norm(vec1)
            norm2 = np.linalg.norm(vec2)
            similarity = dot_product / (norm1 * norm2) if norm1 > 0 and norm2 > 0 else 0
            
        elif similarity_metric == "euclidean":
            # Euclidean distance (converted to similarity)
            distance = np.linalg.norm(vec1 - vec2)
            similarity = 1 / (1 + distance)  # Convert distance to similarity
            
        elif similarity_metric == "dot_product":
            similarity = np.dot(vec1, vec2)
            
        else:
            return {
                "success": False,
                "error": f"Unknown similarity metric: {similarity_metric}"
            }
        
        # Interpret similarity
        if similarity_metric == "cosine":
            if similarity > 0.9:
                interpretation = "Very similar frames"
            elif similarity > 0.7:
                interpretation = "Similar frames"
            elif similarity > 0.5:
                interpretation = "Moderately similar frames"
            elif similarity > 0.3:
                interpretation = "Somewhat similar frames"
            else:
                interpretation = "Very different frames"
        else:
            interpretation = f"Similarity score: {similarity:.4f}"
        
        return {
            "success": True,
            "similarity_score": float(similarity),
            "similarity_metric": similarity_metric,
            "interpretation": interpretation,
            "embedding_dimension": len(vec1)
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

def extract_file_key_from_filename(filename: str) -> Optional[str]:
    """
    Extract Figma file key from filename or return None
    This is a placeholder - you might need to implement based on your naming convention
    """
    # If you store the file key in the filename or have another way to retrieve it
    # For now, return None and handle in calling code
    return None

if __name__ == "__main__":
    try:
        logger.info("Figma2React MCP Server initialized successfully")
        figmaPy = figmapy.FigmaPy(os.getenv("FIGMA_API_TOKEN"))
        mcp.run()
    except Exception as e:
        logger.error(f"Server startup failed: {e}")
        sys.exit(1)