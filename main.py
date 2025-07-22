
import os
from typing import Any, Dict, List
from fastmcp import FastMCP
import httpx
import json
import re
from pathlib import Path

mcp = FastMCP(name="Figma2React MCP")

#Helper functions

# This function fetches data from Figma API with error handling
async def make_figma_request(endpoint: str, headers = {}, params: Dict[str, Any] = None) -> Dict[str, Any]:
  """Make an authenticated request to Figma API with consistent error handling"""
  url = "https://api.figma.com/v1/" + endpoint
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
          
          with open(file_path, "wb") as f:
              f.write(response.content)
          
          return {
              "file_path": str(file_path),
              "url": image_url,
              "format": image_format,
              "size_bytes": len(response.content)
          }
          
  except Exception as e:
      return {"error": f"Failed to download image: {str(e)}"}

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
        
        file_key_match = re.search(r'/design/([a-zA-Z0-9]+)', figma_url)
        if not file_key_match:
            return {"success": False, "error": "Invalid Figma URL format"}
        
        file_key = file_key_match.group(1)
        
        endpoint = f"files/{file_key}"
        params = {}
        
        if depth is not None and depth > 0:
            params["depth"] = max(depth, 1)  
        if include_vector_paths:
            params["geometry"] = "paths"
        
        token = os.getenv('FIGMA_TOKEN')
        if not token:
            return {"success": False, "error": "Figma token is required"}
        
        headers = {
            "X-Figma-Token": token,
            "Content-Type": "application/json"
        }
        
        figma_data = await make_figma_request(endpoint, headers=headers, params=params)
        
        # Check if the API request returned an error
        if "error" in figma_data:
            return {"success": False, "error": figma_data["error"]}

        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(figma_data, f, indent=2, ensure_ascii=False)
        
        file_size = output_path.stat().st_size
        
        return {
            "success": True,
            "file_path": str(output_path.absolute()),
            "file_size": file_size,
            "depth_used": params.get("depth", "unlimited"),
            "vector_paths_included": include_vector_paths,
            "api_params": params
        }
        
    except Exception as e:
        return {"success": False, "error": f"Conversion failed: {str(e)}"}

@mcp.tool(description="Download images from specific nodes as PNG/JPG/SVG")
async def download_figma_images(file_key: str, node_ids: List[str], 
                              output_dir: str = "images", image_format: str = "png", 
                              scale: float = 1.0) -> Dict[str, Any]:
    """Download images from Figma nodes"""
    if not node_ids:
        return {"error": "No node IDs provided"}
    
    # Get Figma token
    token = os.getenv('FIGMA_TOKEN')
    if not token:
        return {"error": "Figma token is required"}
    
    headers = {
        "X-Figma-Token": token,
        "Content-Type": "application/json"
    }
    
    # Create output directory
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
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
        return {"success": False, "error": f"Image download failed: {str(e)}"}

@mcp.tool(description="Create a standard React app using create-react-app")
async def create_react_app(
    app_name: str = "react_app",
    use_typescript: bool = False
) -> Dict[str, Any]:
    """
    Create a standard React app using create-react-app.
    
    Args:
        app_name: Name of the React app directory
        use_typescript: Whether to use TypeScript template
    
    Returns: {success: bool, message: str, output_directory: str}
    """
    import subprocess
    import shutil
    
    try:
        # Check if Node.js is installed (use cmd.exe on Windows)
        try:
            if os.name == 'nt':  # Windows
                result = subprocess.run(["cmd", "/c", "node", "--version"], 
                                      capture_output=True, text=True, check=True)
            else:
                result = subprocess.run(["node", "--version"], 
                                      capture_output=True, text=True, check=True)
            node_version = result.stdout.strip()
        except (subprocess.CalledProcessError, FileNotFoundError):
            return {
                "success": False, 
                "error": "Node.js is not installed. Please install Node.js to create a React app."
            }
        
        # Check if npx is available (use cmd.exe on Windows)
        try:
            if os.name == 'nt':  # Windows
                subprocess.run(["cmd", "/c", "npx", "--version"], 
                              capture_output=True, text=True, check=True)
            else:
                subprocess.run(["npx", "--version"], 
                              capture_output=True, text=True, check=True)
        except (subprocess.CalledProcessError, FileNotFoundError):
            return {
                "success": False, 
                "error": "npx is not available. Please ensure npm is properly installed."
            }
        
        # Ensure parent directory exists and remove existing directory if it exists
        output_path = Path(app_name)
        if output_path.exists():
            shutil.rmtree(output_path)
        
        # Create React app using npx create-react-app (use cmd.exe on Windows)
        if os.name == 'nt':  # Windows
            cmd = ["cmd", "/c", "npx", "create-react-app", str(output_path)]
        else:
            cmd = ["npx", "create-react-app", str(output_path)]
        
        if use_typescript:
            cmd.append("--template")
            cmd.append("typescript")
        
        # Run the command
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        
        if result.returncode != 0:
            return {
                "success": False,
                "error": f"Failed to create React app: {result.stderr or result.stdout}"
            }
        
        return {
            "success": True,
            "message": f"React app '{app_name}' created successfully using Node.js {node_version}",
            "output_directory": str(output_path.absolute()),
            "node_version": node_version,
            "template": "TypeScript" if use_typescript else "JavaScript"
        }
        
    except subprocess.TimeoutExpired:
        return {"success": False, "error": "React app creation timed out (10 minutes)"}
    except Exception as e:
        return {"success": False, "error": f"Failed to create React app: {str(e)}"}

@mcp.tool(description="Add Figma data integration to an existing React app")
async def add_figma_data_to_react_app(
    react_app_dir: str,
    figma_data_file: str
) -> Dict[str, Any]:
    """
    Add Figma data integration to an existing React app.
    Copies the Figma JSON data to the React app's public directory and creates a components folder.
    
    Args:
        react_app_dir: Path to the React app directory
        figma_data_file: Path to the figma_data.json file
    
    Returns: {success: bool, message: str, figma_data_location: str, figma_summary: dict}
    """
    try:
        app_path = Path(react_app_dir)
        if not app_path.exists():
            return {"success": False, "error": f"React app directory '{react_app_dir}' does not exist"}
        
        figma_file = Path(figma_data_file)
        if not figma_file.exists():
            return {"success": False, "error": f"Figma data file '{figma_data_file}' does not exist"}
        
        # Read figma data
        with open(figma_file, 'r', encoding='utf-8') as f:
            figma_data = json.load(f)
        
        # Copy figma data to React app's public directory
        public_dir = app_path / "public"
        figma_data_dest = public_dir / "figma_data.json"
        
        with open(figma_data_dest, 'w', encoding='utf-8') as f:
            json.dump(figma_data, f, indent=2, ensure_ascii=False)
        
        # Create components directory for future use
        src_dir = app_path / "src"
        components_dir = src_dir / "components"
        components_dir.mkdir(exist_ok=True)
        
        # Extract summary information for Claude to use
        figma_summary = {
            "name": figma_data.get("name", "Unknown"),
            "lastModified": figma_data.get("lastModified", "Unknown"),
            "version": figma_data.get("version", "Unknown"),
            "pages": [],
            "total_frames": 0,
            "total_components": 0
        }
        
        if figma_data.get("document") and figma_data["document"].get("children"):
            for page in figma_data["document"]["children"]:
                page_info = {
                    "name": page.get("name", "Unnamed Page"),
                    "type": page.get("type", "Unknown"),
                    "children_count": len(page.get("children", [])),
                    "frames": [],
                    "components": []
                }
                
                if page.get("children"):
                    for child in page["children"]:
                        if child.get("type") == "FRAME":
                            page_info["frames"].append({
                                "name": child.get("name", "Unnamed Frame"),
                                "id": child.get("id", ""),
                                "width": child.get("absoluteBoundingBox", {}).get("width", 0),
                                "height": child.get("absoluteBoundingBox", {}).get("height", 0)
                            })
                            figma_summary["total_frames"] += 1
                        elif child.get("type") == "COMPONENT":
                            page_info["components"].append({
                                "name": child.get("name", "Unnamed Component"),
                                "id": child.get("id", ""),
                                "width": child.get("absoluteBoundingBox", {}).get("width", 0),
                                "height": child.get("absoluteBoundingBox", {}).get("height", 0)
                            })
                            figma_summary["total_components"] += 1
                
                figma_summary["pages"].append(page_info)
        
        return {
            "success": True,
            "message": "Figma data integration added successfully. Ready for custom component creation.",
            "figma_data_location": str(figma_data_dest),
            "components_directory": str(components_dir),
            "figma_summary": figma_summary
        }
        
    except Exception as e:
        return {"success": False, "error": f"Failed to add Figma data integration: {str(e)}"}

@mcp.tool(description="Analyze Figma design data and provide detailed structure information for custom React component creation")
async def analyze_figma_design_structure(
    figma_data_file: str,
    target_page: str = None,
    target_frame: str = None
) -> Dict[str, Any]:
    """
    Analyze Figma design data and provide detailed structure information.
    This tool helps Claude understand the design structure to create custom React components.
    
    Args:
        figma_data_file: Path to the figma_data.json file
        target_page: Specific page name to analyze (optional)
        target_frame: Specific frame name to analyze (optional)
    
    Returns: {success: bool, design_analysis: dict, detailed_nodes: List[dict]}
    """
    try:
        figma_file = Path(figma_data_file)
        if not figma_file.exists():
            return {"success": False, "error": f"Figma data file '{figma_data_file}' does not exist"}
        
        # Read figma data
        with open(figma_file, 'r', encoding='utf-8') as f:
            figma_data = json.load(f)
        
        def analyze_node(node, depth=0):
            """Recursively analyze a node and its children"""
            node_info = {
                "id": node.get("id", ""),
                "name": node.get("name", "Unnamed"),
                "type": node.get("type", "Unknown"),
                "depth": depth,
                "visible": node.get("visible", True),
                "styles": {},
                "constraints": node.get("constraints", {}),
                "children_count": len(node.get("children", []))
            }
            
            # Extract styling information
            if "absoluteBoundingBox" in node:
                bbox = node["absoluteBoundingBox"]
                node_info["styles"]["position"] = {
                    "x": bbox.get("x", 0),
                    "y": bbox.get("y", 0),
                    "width": bbox.get("width", 0),
                    "height": bbox.get("height", 0)
                }
            
            if "backgroundColor" in node:
                bg = node["backgroundColor"]
                node_info["styles"]["backgroundColor"] = f"rgba({int(bg.get('r', 0)*255)}, {int(bg.get('g', 0)*255)}, {int(bg.get('b', 0)*255)}, {bg.get('a', 1)})"
            
            if "fills" in node:
                node_info["styles"]["fills"] = node["fills"]
            
            if "strokes" in node:
                node_info["styles"]["strokes"] = node["strokes"]
            
            if "effects" in node:
                node_info["styles"]["effects"] = node["effects"]
            
            if "cornerRadius" in node:
                node_info["styles"]["borderRadius"] = node["cornerRadius"]
            
            # Extract text-specific properties
            if node.get("type") == "TEXT":
                if "characters" in node:
                    node_info["text_content"] = node["characters"]
                if "style" in node:
                    node_info["text_style"] = node["style"]
            
            # Extract vector/shape properties
            if node.get("type") in ["VECTOR", "STAR", "POLYGON", "ELLIPSE", "RECTANGLE"]:
                node_info["shape_type"] = node.get("type")
            
            # Recursively analyze children
            children_analysis = []
            if node.get("children"):
                for child in node["children"]:
                    children_analysis.append(analyze_node(child, depth + 1))
            
            node_info["children"] = children_analysis
            return node_info
        
        design_analysis = {
            "document_name": figma_data.get("name", "Unknown"),
            "last_modified": figma_data.get("lastModified", "Unknown"),
            "version": figma_data.get("version", "Unknown"),
            "pages_count": 0,
            "total_frames": 0,
            "total_components": 0,
            "analyzed_structures": []
        }
        
        detailed_nodes = []
        
        if figma_data.get("document") and figma_data["document"].get("children"):
            design_analysis["pages_count"] = len(figma_data["document"]["children"])
            
            for page in figma_data["document"]["children"]:
                page_name = page.get("name", "Unnamed Page")
                
                # Skip if target_page specified and this is not it
                if target_page and page_name != target_page:
                    continue
                
                page_analysis = {
                    "page_name": page_name,
                    "page_type": page.get("type", "Unknown"),
                    "frames": [],
                    "components": []
                }
                
                if page.get("children"):
                    for child in page["children"]:
                        child_name = child.get("name", "Unnamed")
                        child_type = child.get("type", "Unknown")
                        
                        # Skip if target_frame specified and this is not it
                        if target_frame and child_name != target_frame:
                            continue
                        
                        if child_type == "FRAME":
                            design_analysis["total_frames"] += 1
                            frame_analysis = analyze_node(child, 0)
                            page_analysis["frames"].append({
                                "name": child_name,
                                "id": child.get("id", ""),
                                "structure": frame_analysis
                            })
                            detailed_nodes.append(frame_analysis)
                            
                        elif child_type == "COMPONENT":
                            design_analysis["total_components"] += 1
                            component_analysis = analyze_node(child, 0)
                            page_analysis["components"].append({
                                "name": child_name,
                                "id": child.get("id", ""),
                                "structure": component_analysis
                            })
                            detailed_nodes.append(component_analysis)
                
                design_analysis["analyzed_structures"].append(page_analysis)
        
        return {
            "success": True,
            "design_analysis": design_analysis,
            "detailed_nodes": detailed_nodes,
            "suggestions": {
                "recommended_approach": "Create React components based on the frame/component structure",
                "styling_notes": "Use CSS-in-JS or styled-components for complex styling",
                "layout_recommendation": "Consider using CSS Grid or Flexbox for responsive layouts"
            }
        }
        
    except Exception as e:
        return {"success": False, "error": f"Failed to analyze Figma design structure: {str(e)}"}
  
if __name__ == "__main__":
    mcp.run(transport="stdio")
