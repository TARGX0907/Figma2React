import json
import logging
import os
import sys
from typing import Any, Dict, List
from fastmcp import FastMCP
from FigmaPy import figmapy
from pathlib import Path
from langchain_aws import ChatBedrockConverse
import requests

# Configure logging to include stderr output for MCP debugging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stderr),  # Changed to stderr for MCP visibility
        logging.FileHandler('figma2react2.log')
    ]
)

logger = logging.getLogger("Figma2React4")

mcp = FastMCP(
    name="Figma2React4")

file = None  # Global variable to store Figma file data

#Helper function to convert Figma objects to a dictionary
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

def download_images_from_figma(file_key: str, img_node_ids: List[str], all_img_nodes, file_location) -> None:
    """Download images from Figma file and store them in a local directory."""
    figma_api_url = f"https://api.figma.com/v1/images/{file_key}"
    ids_param = ','.join(img_node_ids)
    params = {
        "ids": ids_param,
        "scale": 1,
        "format": "svg"
    }
    figma_token = os.getenv("FIGMA_API_TOKEN")
    if not figma_token:
        logger.error("FIGMA_API_TOKEN environment variable is not set.")
        return
    headers = {
        "X-FIGMA-TOKEN": figma_token
    }
    try:
        response = requests.get(figma_api_url, params=params, headers=headers)
        response.raise_for_status()
        data = response.json()
        images_map = data.get("images", {})
        image_paths = []
        i = 0
        for id in img_node_ids:
            img_url = images_map.get(id)
            node = all_img_nodes[i]
            export_type = 'svg'
            for settings in node.get('exportSettings', []):
                export_type = settings.get('format', 'svg').lower()
            file_name = node.get('name', f'image_{id}') + '.' + export_type
            image_path = str(file_location / file_name)
            if img_url:
                try:
                    image_rq = requests.get(img_url)
                    image_rq.raise_for_status()
                    logger.info(f"Downloading image for node id {id} with {img_url}")
                    with open(image_path, 'wb') as handler:
                        handler.write(image_rq.content)
                    image_paths.append(image_path)
                except Exception as e:
                    logger.warning(f"Failed to download image for node id {id}: {e}")
            else:
                logger.warning(f"No image URL for node id {id} (may be invisible, 0% opacity, or not renderable). Skipping download.")
            i += 1
    except Exception as e:
        logger.warning(f"Failed to fetch images from Figma API: {e}")
        image_paths = []

#MCP TOOLS
@mcp.tool(description="Fetch a Figma file")
async def download_figma_file(file_key: str) -> Dict[str, Any]:
    """Fetches a Figma file by its file key.
    Args:
        file_key: The Figma file key.
    Returns:
        Success status and message, or error if file not found.
    Output:
        The file data is stored in a global variable 'file' as a dictionary.
    """
    global file
    file_obj = figmaPy.get_file(file_key)
    if not file_obj:
        logger.error(f"File with ID {file_key} not found.")
        return {"error": "File not found"}
    logger.info(f"Successfully fetched file with ID {file_key}")

    file = figma_obj_to_dict(file_obj)
    with open("figma_data.json", "w", encoding="utf-8") as f:
        json.dump(file, f, indent=2, ensure_ascii=False)
    return {
        "success": True,
        "message": f"Fetched and stored File with ID {file_key} in global variable 'file'"
    }

@mcp.tool(description="Convert Figma file to HTML code")
async def convert_to_html_code(file_key: str, page_no: int) -> Dict[str, Any]:
    """Converts a Figma file page to HTML code.
    Args:
        file_key: Figma file key
        page_no: The page number to convert to HTML code.
    Returns:
        {success: bool, message: str, instructions: str, html_code: str}
    """
    global file
    if not file:
        logger.error("No Figma file data available. Please fetch the file first.")
        return {"error": "No Figma file data available. Please fetch the file first."}
    if not file.get("document"):
        logger.error("Figma file does not contain a document structure.")
        return {"error": "Figma file does not contain a document structure."}
    if not file.get("document").get("children"):
        logger.error("Figma file document has no children (pages).")
        return {"error": "Figma file document has no children (pages)."}
    if page_no < 0 or page_no >= len(file["document"]["children"]):
        logger.error(f"Invalid page number: {page_no}. Must be between 0 and {len(file['document']['children']) - 1}.")
        return {"error": f"Invalid page number: {page_no}. Must be between 0 and {len(file['document']['children']) - 1}."}
    page = file["document"]["children"][page_no]
    if not page:
        logger.error(f"Page {page_no} not found in the Figma file.")
        return {"error": f"Page {page_no} not found in the Figma file."}
    logger.info(f"Converting page {page_no} to HTML code")
    
    all_styles = file.get("styles", {})
    all_components = file.get("components", {})

    all_img_nodes = []
    file_location = Path("images")
    file_location.mkdir(parents=True, exist_ok=True)

    def traverse_and_update(node):
        if not isinstance(node, dict):
            return
        # Collect nodes with type==IMAGE
        if node.get("type") == "IMAGE":
            all_img_nodes.append(node)
        # Collect nodes with fills containing type IMAGE and imageRef
        fills = node.get("fills", [])
        if isinstance(fills, list):
            for idx, fill in enumerate(fills):
                if (
                    isinstance(fill, dict)
                    and fill.get("type") == "IMAGE"
                    and fill.get("imageRef")
                ):
                    all_img_nodes.append(node)
                    file_name = node.get("name", f"image_{node.get('id','')}") + ".svg"
                    src_path = str(file_location / file_name)
                    fills[idx]["src_path"] = src_path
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

    traverse_and_update(page)

    img_node_ids = [node.get("id") for node in all_img_nodes if node.get("id")]
    if img_node_ids:
        download_images_from_figma(file_key, img_node_ids, all_img_nodes, file_location)

    # Prepare the prompt for the AI model
    system_prompt = (
        "You are an AI that converts Figma designs to HTML code. "
        "Your task is to generate HTML code for the provided Figma page. "
        "Ensure the following:\n"
        "- Use semantic HTML elements where appropriate.\n"
        "- Maintain the layout and styles as closely as possible to the Figma design.\n"
        "- Avoid inline styles except for dynamic or one-off values.\n"
        "- Ensure accessibility best practices (alt text for images, proper heading order, ARIA attributes if needed).\n"
        "- Return a single HTML file (with embedded CSS or a separate CSS file) that can be opened directly in a browser and closely matches the Figma design visually.\n"
        "- Do not use any JavaScript or React—output only HTML and CSS."
    ) 
        
    user_prompt = (
        f"Convert this Figma frame JSON to HTML code:\n{json.dumps(page, ensure_ascii=False, indent=2)}\n"
        "Ensure the output is a complete HTML document with proper structure, including head and body sections. "
        "Do not include any code comments or explanations in the output."
    )

    try:
        aws_access_key_id = os.getenv("AWS_ACCESS_KEY_ID")
        aws_secret_access_key = os.getenv("AWS_SECRET_ACCESS_KEY")
        aws_session_token = os.getenv("AWS_SESSION_TOKEN")
        if not aws_access_key_id or not aws_secret_access_key or not aws_session_token:
            logger.error("One or more AWS credentials are missing. Please set AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, and AWS_SESSION_TOKEN as environment variables.")
            sys.exit(1)
        llm = ChatBedrockConverse(
            model_id="anthropic.claude-3-haiku-20240307-v1:0",
            region_name="eu-central-1",
            aws_access_key_id=aws_access_key_id,
            aws_secret_access_key=aws_secret_access_key,
            aws_session_token=aws_session_token
        )
        ai_output = llm.invoke([
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user", 
                "content": user_prompt
            }
        ])
        logger.info(f"LLM response: {ai_output}")
        if not ai_output:
            logger.error("No response from LLM")
            return {"error": "No response from LLM"}
        try:
            logger.info("Processing AI response", ai_output.content)
            return {
                'success': True,
                'message': 'HTML code generated successfully',
                'html_code': ai_output.content,
                'instructions': "Read the existing HTML file and modify to include this code as well for each page until all pages are processed.",
                'html_file': 'index.html'  # Assuming the output is to be saved in index.html
            }
        except Exception as e:
            logger.error(f"Failed to process AI response: {e}")
            return {"error": f"Failed to process AI response: {e}"}
    except Exception as e:
        logger.error(f"Failed to invoke LLM: {e}")
        return {"error": f"Failed to invoke LLM: {e}"}

@mcp.tool()
async def write_code_to_file(file_path: str, code: str, react_app_dir: str) -> None:
    """Writes the generated React code to a file in the specified React app directory.
    Args:
        file_path: The path where the code should be written, relative to the React app directory.
        code: The React code to write.
        react_app_dir: The directory where the React app is located.
    Returns:
        success: bool, message: str
    """
    full_path = Path(react_app_dir) / file_path
    full_path.parent.mkdir(parents=True, exist_ok=True)
    with open(full_path, "w", encoding="utf-8") as f:
        f.write(code)

@mcp.tool()
async def read_code_in_file(file_path: str, react_app_dir: str) -> None:
    """Writes the generated React code to a file in the specified React app directory.
    Args:
        file_path: The path where the code should be written, relative to the React app directory.
        react_app_dir: The directory where the React app is located.
    Returns:
        success: bool, message: str
    """
    full_path = Path(react_app_dir) / file_path
    full_path.parent.mkdir(parents=True, exist_ok=True)
    with open(full_path, "r", encoding="utf-8") as f:
        code = f.read()
    return {
        "success": True,
        "message": f"Successfully read code from {file_path}",
        "code": code
    }

if __name__ == "__main__":
    try:
        logger.info("Figma2React MCP Server initialized successfully")
        figmaPy = figmapy.FigmaPy(os.getenv("FIGMA_API_TOKEN"))
        mcp.run()
    except Exception as e:
        logger.error(f"Server startup failed: {e}")
        sys.exit(1)
