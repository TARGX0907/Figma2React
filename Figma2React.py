import os
import re
import json
import httpx
from typing import Dict, Any, List, Optional
from pathlib import Path
from langchain_aws import ChatBedrockConverse
from mcp.server.fastmcp import FastMCP

mcp = FastMCP()
# Figma2React Integration
class Figma2React:
    def __init__(self, token: str):
        """Initialize Figma2React converter with API token"""
        if not token:
            raise ValueError("Figma token is required")
        
        self.figma_api_url = "https://api.figma.com/v1/"
        self.token = token

    @mcp.tool()
    def extract_file_key(self, figma_url: str) -> Optional[str]:
        """Extract file key from Figma URL"""
        patterns = [
            r"figma\.com/design/([a-zA-Z0-9]+)",
            r"figma\.com/file/([a-zA-Z0-9]+)",
            r"figma\.com/proto/([a-zA-Z0-9]+)"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, figma_url)
            if match:
                return match.group(1)
        
        return None

    @mcp.tool()
    async def make_figma_request(self, endpoint: str, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """Make an authenticated request to Figma API with consistent error handling"""
        token = os.getenv('FIGMA_TOKEN')
        headers = {"X-Figma-Token": token}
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

    @mcp.tool()
    async def figma_to_json_with_depth(self, file_key: str, output_path: str = "figma_data.json", 
                                     depth: int = None, node_ids: List[str] = None, 
                                     geometry: str = None, plugin_data: str = None, 
                                     branch_data: bool = False) -> Dict[str, Any]:
        """Convert Figma file to JSON with depth control and other parameters"""
        try:
            # Build parameters for the API request
            params = {}
            if depth is not None:
                params["depth"] = depth
            if node_ids:
                params["ids"] = ",".join(node_ids)
            if geometry:
                params["geometry"] = geometry
            if plugin_data:
                params["plugin_data"] = plugin_data
            if branch_data:
                params["branch_data"] = str(branch_data).lower()
            
            # Get file data with parameters
            data = await self.make_figma_request(f"files/{file_key}", params)
            
            if "error" in data:
                return data
            
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

            return {
                "success": True,
                "file_path": output_path,
                "depth_used": depth,
                "node_ids_requested": node_ids,
                "parameters_used": params
            }
            
        except Exception as e:
            return {"error": f"Conversion failed: {str(e)}"}

    @mcp.tool()
    async def figma_to_json(self, file_key: str, output_path: str = "figma_data.json") -> Dict[str, Any]:
        """Convert Figma file to JSON with comprehensive data extraction"""
        try:
            # Get file data
            data = await self.make_figma_request(f"files/{file_key}")
            
            if "error" in data:
                return data
            
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

            return {
                "success": True,
                "file_path": output_path
            }
            
        except Exception as e:
            return {"error": f"Conversion failed: {str(e)}"}

    @mcp.tool()
    async def download_figma_images(self, file_key: str, node_ids: List[str], 
                                  output_dir: str = "images", image_format: str = "png", 
                                  scale: float = 1.0) -> Dict[str, Any]:
        """Download images from Figma nodes"""
        if not node_ids:
            return {"error": "No node IDs provided"}
        
        # Create output directory
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        params = {
            "ids": ",".join(node_ids),
            "format": image_format,
            "scale": str(scale)
        }
        
        try:
            # Get image URLs
            data = await self.make_figma_request(f"images/{file_key}", params)
            
            if "error" in data:
                return data
            
            if "err" in data and data["err"] is not None:
                return {"error": f"Figma API error: {data['err']}"}
            
            # Download images
            downloaded_images = {}
            for node_id, image_url in data.get("images", {}).items():
                if image_url:
                    image_data = await self.download_single_image(image_url, output_dir, node_id, image_format)
                    if "error" not in image_data:
                        downloaded_images[node_id] = image_data
            
            return {
                "success": True,
                "downloaded_count": len(downloaded_images),
                "images": downloaded_images,
                "output_directory": output_dir
            }
            
        except Exception as e:
            return {"error": f"Image download failed: {str(e)}"}

    @mcp.tool()
    async def download_single_image(self, image_url: str, output_dir: str, node_id: str, 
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

    @mcp.tool()
    async def generate_react_components_from_figma_nodes(self, file_key: str, depth: int = 3, 
                                                        bedrock_client=None, mcp_instance=None) -> Dict[str, Any]:
        """
        Traverse nodes using BFS and generate React code using Bedrock
        
        Requirements:
        1. Perform BFS traversal of document
        2. After each level, invoke model with parent node and current level nodes (excluding children)
        3. Include referenced components and styles
        4. Maintain prototype interactions
        5. Download images for nodes that contain image data
        6. Generate React code for each level
        """
        try:
            # Get Figma data
            figma_data = await self.make_figma_request(f"files/{file_key}")
            if "error" in figma_data:
                return figma_data
            
            # Extract components and styles for reference
            components = figma_data.get("components", {})
            styles = figma_data.get("styles", {})
            
            generated_components = {}
            all_downloaded_images = {}
            
            # Initialize BFS with document root
            current_level_nodes = [figma_data.get("document")]
            parent_node = None
            level = 0
            
            while current_level_nodes and level < depth:
                # Prepare current level data for model (exclude children to avoid deep nesting)
                level_nodes_clean = []
                referenced_component_ids = set()
                referenced_style_ids = set()
                prototype_interactions = []
                image_node_ids = []
                
                for node in current_level_nodes:
                    if node:
                        # Create clean node copy without children
                        clean_node = self._clean_node_for_model(node)
                        level_nodes_clean.append(clean_node)
                        
                        # Collect nodes that might contain images
                        if self._node_has_image_content(node):
                            if "id" in node:
                                image_node_ids.append(node["id"])
                        
                        # Collect referenced components
                        if "componentId" in node:
                            referenced_component_ids.add(node["componentId"])
                        
                        # Collect referenced styles
                        if "styles" in node:
                            for style_type, style_id in node["styles"].items():
                                referenced_style_ids.add(style_id)
                        
                        # Collect prototype interactions - use actual Figma interaction data
                        if "interactions" in node and node["interactions"]:
                            prototype_interactions.extend(node["interactions"])
                
                # Download images for this level if any image nodes found
                level_downloaded_images = {}
                if image_node_ids:
                    try:
                        download_result = await self.download_figma_images(
                            file_key, 
                            image_node_ids, 
                            output_dir=f"images/level_{level}",
                            image_format="png",
                            scale=2.0  # Higher resolution for better quality
                        )
                        if "images" in download_result:
                            level_downloaded_images = download_result["images"]
                            all_downloaded_images.update(level_downloaded_images)
                    except Exception as e:
                        pass  # Silently handle image download failures
                
                # Prepare parent node data (also without children)
                parent_node_clean = None
                if parent_node:
                    parent_node_clean = self._clean_node_for_model(parent_node)
                
                # Collect referenced components and styles data
                referenced_components = {}
                for comp_id in referenced_component_ids:
                    if comp_id in components:
                        referenced_components[comp_id] = self._clean_node_for_model(components[comp_id])
                
                referenced_styles_data = {}
                for style_id in referenced_style_ids:
                    # Check all style types
                    for style_type, style_dict in styles.items():
                        if style_id in style_dict:
                            referenced_styles_data[style_id] = style_dict[style_id]
                
                # Send to Bedrock for React code generation
                if level_nodes_clean and bedrock_client:
                    # Check if model supports vision capabilities
                    model_has_vision = self._model_supports_vision(bedrock_client)
                    
                    model_input = {
                        "level": level,
                        "parent_node": parent_node_clean,
                        "current_level_nodes": level_nodes_clean,
                        "referenced_components": referenced_components,
                        "referenced_styles": referenced_styles_data,
                        "prototype_interactions": prototype_interactions
                    }
                    
                    # Only include image data if model supports vision
                    if model_has_vision and level_downloaded_images:
                        model_input["downloaded_images"] = level_downloaded_images
                    elif level_downloaded_images:
                        # For non-vision models, just include image metadata (paths, names)
                        model_input["image_metadata"] = {
                            node_id: {
                                "file_path": img_data.get("file_path", ""),
                                "format": img_data.get("format", ""),
                                "node_id": node_id
                            }
                            for node_id, img_data in level_downloaded_images.items()
                        }
                    
                    await self.generate_react_code(bedrock_client,
                                                mcp_instance, generated_components, level, level_nodes_clean, prototype_interactions, level_downloaded_images, parent_node_clean, referenced_components, referenced_styles_data, model_has_vision, model_input)
                
                # Prepare next level (BFS)
                next_level_nodes = []
                next_parent = None
                
                for node in current_level_nodes:
                    if node and "children" in node and node["children"]:
                        # Set parent for next level (use first node with children as representative parent)
                        if next_parent is None:
                            next_parent = node
                        next_level_nodes.extend(node["children"])
                
                # Update for next iteration
                current_level_nodes = next_level_nodes
                parent_node = next_parent
                level += 1
            
            return {
                "success": True,
                "levels_processed": level,
                "total_components": len(components),
                "total_styles": sum(len(style_dict) for style_dict in styles.values()),
                "total_images_downloaded": len(all_downloaded_images),
                "generated_components": generated_components,
                "all_downloaded_images": all_downloaded_images
            }
            
        except Exception as e:
            return {"error": f"Node traversal failed: {str(e)}"}

    @mcp.tool()
    async def generate_react_with_api_depth(self, file_key: str, depth: int = 3, 
                                          bedrock_client=None, mcp_instance=None,
                                          node_ids: List[str] = None) -> Dict[str, Any]:
        """
        Generate React components using Figma API's depth parameter for efficient traversal
        
        This method leverages the Figma API's built-in depth parameter instead of 
        client-side BFS traversal, which is more efficient and reduces API calls.
        """
        try:
            # Use Figma API's depth parameter to get only the levels we need
            params = {"depth": depth}
            if node_ids:
                params["ids"] = ",".join(node_ids)
            
            # Get Figma data with controlled depth
            figma_data = await self.make_figma_request(f"files/{file_key}", params)
            if "error" in figma_data:
                return figma_data
            
            # Extract components and styles for reference
            components = figma_data.get("components", {})
            styles = figma_data.get("styles", {})
            
            generated_components = {}
            all_downloaded_images = {}
            
            # Process each level efficiently
            document = figma_data.get("document", {})
            
            # Level 0: Document root
            if depth >= 1:
                await self._process_level_for_react(
                    level=0,
                    nodes=[document],
                    parent_node=None,
                    file_key=file_key,
                    components=components,
                    styles=styles,
                    bedrock_client=bedrock_client,
                    mcp_instance=mcp_instance,
                    generated_components=generated_components,
                    all_downloaded_images=all_downloaded_images
                )
            
            # Level 1: Pages/Canvas nodes
            if depth >= 2 and "children" in document:
                await self._process_level_for_react(
                    level=1,
                    nodes=document["children"],
                    parent_node=document,
                    file_key=file_key,
                    components=components,
                    styles=styles,
                    bedrock_client=bedrock_client,
                    mcp_instance=mcp_instance,
                    generated_components=generated_components,
                    all_downloaded_images=all_downloaded_images
                )
            
            # Level 2+: Top-level objects and deeper
            if depth >= 3:
                for page in document.get("children", []):
                    if "children" in page:
                        current_level = 2
                        current_nodes = page["children"]
                        parent = page
                        
                        while current_nodes and current_level < depth:
                            await self._process_level_for_react(
                                level=current_level,
                                nodes=current_nodes,
                                parent_node=parent,
                                file_key=file_key,
                                components=components,
                                styles=styles,
                                bedrock_client=bedrock_client,
                                mcp_instance=mcp_instance,
                                generated_components=generated_components,
                                all_downloaded_images=all_downloaded_images
                            )
                            
                            # Prepare next level
                            next_nodes = []
                            for node in current_nodes:
                                if "children" in node:
                                    next_nodes.extend(node["children"])
                            
                            current_nodes = next_nodes
                            current_level += 1
            
            return {
                "success": True,
                "levels_processed": depth,
                "total_components": len(components),
                "total_styles": sum(len(style_dict) for style_dict in styles.values()),
                "total_images_downloaded": len(all_downloaded_images),
                "generated_components": generated_components,
                "all_downloaded_images": all_downloaded_images,
                "method": "api_depth_optimized"
            }
            
        except Exception as e:
            return {"error": f"Optimized React generation failed: {str(e)}"}

    @mcp.tool()
    async def _process_level_for_react(self, level: int, nodes: List[Dict], parent_node: Dict,
                                     file_key: str, components: Dict, styles: Dict,
                                     bedrock_client, mcp_instance, generated_components: Dict,
                                     all_downloaded_images: Dict):
        """Process a single level of nodes for React generation"""
        try:
            # Prepare level data
            level_nodes_clean = []
            referenced_component_ids = set()
            referenced_style_ids = set()
            prototype_interactions = []
            image_node_ids = []
            
            for node in nodes:
                if node:
                    # Create clean node copy without children
                    clean_node = self._clean_node_for_model(node)
                    level_nodes_clean.append(clean_node)
                    
                    # Collect nodes that might contain images
                    if self._node_has_image_content(node):
                        if "id" in node:
                            image_node_ids.append(node["id"])
                    
                    # Collect referenced components
                    if "componentId" in node:
                        referenced_component_ids.add(node["componentId"])
                    
                    # Collect referenced styles
                    if "styles" in node:
                        for style_type, style_id in node["styles"].items():
                            referenced_style_ids.add(style_id)
                    
                    # Collect prototype interactions
                    if "interactions" in node and node["interactions"]:
                        prototype_interactions.extend(node["interactions"])
            
            # Download images for this level if any image nodes found
            level_downloaded_images = {}
            if image_node_ids:
                try:
                    download_result = await self.download_figma_images(
                        file_key, 
                        image_node_ids, 
                        output_dir=f"images/level_{level}",
                        image_format="png",
                        scale=2.0
                    )
                    if "images" in download_result:
                        level_downloaded_images = download_result["images"]
                        all_downloaded_images.update(level_downloaded_images)
                except Exception as e:
                    pass  # Silently handle image download failures
            
            # Prepare parent node data
            parent_node_clean = None
            if parent_node:
                parent_node_clean = self._clean_node_for_model(parent_node)
            
            # Collect referenced components and styles data
            referenced_components = {}
            for comp_id in referenced_component_ids:
                if comp_id in components:
                    referenced_components[comp_id] = self._clean_node_for_model(components[comp_id])
            
            referenced_styles_data = {}
            for style_id in referenced_style_ids:
                for style_type, style_dict in styles.items():
                    if style_id in style_dict:
                        referenced_styles_data[style_id] = style_dict[style_id]
            
            # Generate React code for this level
            if level_nodes_clean and bedrock_client:
                model_has_vision = self._model_supports_vision(bedrock_client)
                
                model_input = {
                    "level": level,
                    "parent_node": parent_node_clean,
                    "current_level_nodes": level_nodes_clean,
                    "referenced_components": referenced_components,
                    "referenced_styles": referenced_styles_data,
                    "prototype_interactions": prototype_interactions
                }
                
                # Include image data
                if model_has_vision and level_downloaded_images:
                    model_input["downloaded_images"] = level_downloaded_images
                elif level_downloaded_images:
                    model_input["image_metadata"] = {
                        node_id: {
                            "file_path": img_data.get("file_path", ""),
                            "format": img_data.get("format", ""),
                            "node_id": node_id
                        }
                        for node_id, img_data in level_downloaded_images.items()
                    }
                
                await self.generate_react_code(bedrock_client,
                                            mcp_instance, generated_components, level, 
                                            level_nodes_clean, prototype_interactions, 
                                            level_downloaded_images, parent_node_clean, 
                                            referenced_components, referenced_styles_data, 
                                            model_has_vision, model_input)
        
        except Exception as e:
            generated_components[f"level_{level}"] = {
                "error": f"Level processing failed: {str(e)}"
            }

    @mcp.tool()
    async def generate_react_code(self, bedrock_client, mcp_instance, generated_components, level, level_nodes_clean, prototype_interactions, level_downloaded_images, parent_node_clean, referenced_components, referenced_styles_data, model_has_vision, model_input):
        prompt = f"""
                    Generate React component code for Figma design nodes at level {level}.
                    Context:
                    {json.dumps(model_input, indent=2)}
                    Requirements:
                    1. Create functional React components with proper hierarchy
                    2. Apply CSS styling based on Figma properties (fills, strokes, effects, etc.)
                    3. Handle layout constraints and positioning
                    4. Implement prototype interactions as onClick handlers
                    5. Use referenced components as reusable sub-components
                    6. Apply referenced styles consistently
                    7. Handle typography, colors, spacing, and effects
                    8. Maintain component relationships and data flow
                    9. {"Include downloaded images using proper img tags with local file paths" if model_has_vision else "Use image_metadata to create img tags with proper file paths for any images"}
                    Return complete React code with components and styling.
                    """
        
        # print(f"Generating React code with prompt: {prompt[:1000]}...")  # Log first 1000 chars of prompt
                    
        try:
            # react_code = await bedrock_client.chat_with_tools(prompt, mcp_instance)
            llm= ChatBedrockConverse(
                model_id=bedrock_client.model_id,
                aws_access_key_id= bedrock_client.aws_access_key_id,
                aws_secret_access_key= bedrock_client.aws_secret_access_key,
                aws_session_token= bedrock_client.aws_session_token,
                region_name= bedrock_client.region_name,
            )

            messages = [
                {"role": "system", "content": "You are a React code generator."},
                {"role": "user", "content": prompt}
            ]

            react_code_request = await llm.ainvoke(messages)
            react_code = react_code_request.content
            


            generated_components[f"level_{level}"] = {
                            "parent_node": parent_node_clean,
                            "nodes": level_nodes_clean,
                            "referenced_components": referenced_components,
                            "referenced_styles": referenced_styles_data,
                            "prototype_interactions": prototype_interactions,
                            "downloaded_images": level_downloaded_images,
                            "react_code": react_code
                        }
        except Exception as e:
            generated_components[f"level_{level}"] = {
                            "parent_node": parent_node_clean,
                            "nodes": level_nodes_clean,
                            "referenced_components": referenced_components,
                            "referenced_styles": referenced_styles_data,
                            "prototype_interactions": prototype_interactions,
                            "downloaded_images": level_downloaded_images,
                            "error": f"Bedrock generation failed: {str(e)}"
                        }
    
    @mcp.tool()
    def _node_has_image_content(self, node: Dict[str, Any]) -> bool:
        """Check if a node contains image content that should be downloaded"""
        if not node:
            return False
        
        node_type = node.get("type", "")
        
        # Check for explicit image types
        if node_type in ["RECTANGLE", "ELLIPSE", "VECTOR", "STAR", "POLYGON"]:
            # Check if node has image fills
            fills = node.get("fills", [])
            for fill in fills:
                if fill.get("type") == "IMAGE":
                    return True
        
        # Check for specific image-related names or properties
        node_name = node.get("name", "").lower()
        if any(keyword in node_name for keyword in ["image", "img", "photo", "picture", "icon", "logo"]):
            return True
        
        # Check for background images
        backgrounds = node.get("background", [])
        for bg in backgrounds:
            if bg.get("type") == "IMAGE":
                return True
        
        return False
    
    @mcp.tool()
    def _clean_node_for_model(self, node: Dict[str, Any]) -> Dict[str, Any]:
        """Remove children and other heavy data from node for model input"""
        if not node:
            return node
            
        # Create a copy and remove children to prevent deep nesting
        clean_node = node.copy()
        
        # Remove children but keep reference to child count
        if "children" in clean_node:
            child_count = len(clean_node["children"]) if clean_node["children"] else 0
            clean_node["childCount"] = child_count
            del clean_node["children"]
        
        # Keep important properties for React generation
        # Remove large data that's not needed for component generation
        keys_to_remove = ["overrides"]  # Component overrides can be large
        
        for key in keys_to_remove:
            if key in clean_node:
                del clean_node[key]
        
        return clean_node
    
    @mcp.tool()
    def _model_supports_vision(self, bedrock_client) -> bool:
        """Check if the current model supports vision capabilities"""
        if not bedrock_client or not hasattr(bedrock_client, 'model_id'):
            return False
        
        model_id = bedrock_client.model_id.lower()
        
        # Vision-capable models
        vision_models = [
            'claude-3-5-sonnet',
            'claude-3-sonnet', 
            'claude-3-opus',
            'claude-3-haiku'  # Note: Haiku doesn't have vision, this is incorrect
        ]
        
        # Remove haiku from vision models as it doesn't support vision
        vision_models = [
            'claude-3-5-sonnet',
            'claude-3-sonnet', 
            'claude-3-opus'
        ]
        
        return any(vision_model in model_id for vision_model in vision_models)

    @mcp.tool()
    async def extract_all_data(self, file_key: str, output_path: str = "comprehensive_figma_data.json") -> Dict[str, Any]:
        """Extract comprehensive Figma data including components, styles, and structured tree"""
        try:
            # Get file data with all details
            figma_data = await self.make_figma_request(f"files/{file_key}")
            
            if "error" in figma_data:
                return figma_data
            
            # Extract and organize data
            extracted_data = {
                "metadata": {
                    "name": figma_data.get("name", ""),
                    "lastModified": figma_data.get("lastModified", ""),
                    "version": figma_data.get("version", ""),
                    "thumbnailUrl": figma_data.get("thumbnailUrl", "")
                },
                "document": figma_data.get("document", {}),
                "components": figma_data.get("components", {}),
                "styles": figma_data.get("styles", {}),
                "raw_data": figma_data  # Keep original for reference
            }
            
            # Save comprehensive data
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(extracted_data, f, indent=2, ensure_ascii=False)
            
            return {
                "success": True,
                "file_path": output_path,
                "components_count": len(extracted_data["components"]),
                "styles_count": sum(len(style_dict) for style_dict in extracted_data["styles"].values())
            }
            
        except Exception as e:
            return {"error": f"Data extraction failed: {str(e)}"}
