import json
import logging
import time
from fastmcp import FastMCP
import sys
import argparse
from typing import Any, Dict, List, TypedDict
import os
import re
from pathlib import Path
from FigmaPy import figmapy
import requests
from langchain_aws import ChatBedrockConverse
from pydantic import BaseModel
from typing import List

# Configure logging to include stderr output for MCP debugging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stderr),  # Changed to stderr for MCP visibility
        logging.FileHandler('figma2react2.log')
    ]
)

logger = logging.getLogger("Figma2React")

# Log startup
logger.info("Starting Figma2React MCP Server...")

file = None
# Get Figma token from environment variable only
figma_token = os.getenv("FIGMA_API_TOKEN", "")
if not figma_token:
    logger.error("Figma token not provided. Set FIGMA_API_TOKEN as an environment variable.")
    sys.exit(1)

try:
    mcp = FastMCP("Figma2React5")
    logger.info(f"FastMCP instance created successfully: {mcp}")
    figmaPy = figmapy.FigmaPy(figma_token)
    logger.info("FigmaPy instance created successfully")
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
    logger.info("ChatBedrockConverse instance created successfully")
except Exception as e:
    logger.error(f"Failed to create FastMCP instance: {e}")
    sys.exit(1)

class FileCode(BaseModel):
    """Individual file with its path and code content"""
    file_path: str
    code: str

class File_Code_List(BaseModel):
    """List of files with their code content"""
    file_code_list: List[FileCode]
    

# Define the MCP methods
@mcp.tool(description="Create a React app from a pre-bundled template and store the shared components and styles in bundle.txt")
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

# Utility: Recursively convert FigmaPy objects to dicts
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

@mcp.tool()
async def get_figma_file_description()-> Dict[str, Any]:
    """
    Returns a description of the Figma file, including its name, ID, and number of pages.
    Components and styles are also included in the description.
    """
    return {
        "no_of_pages": len(file.get("document", {}).get("children", [])[0].get("children", [])),
        "components": list(file.get("components", {})),
        "styles": list(file.get("styles", {})),
        "instructions": "Create a react-app",
    }

@mcp.tool()
async def convert_to_html_code_from_file(file_path: str, page_no: int, file_key: str) -> Dict[str, Any]:
    """
    Generates HTML code for the respective Figma file page.
    Requires to call get_figma_file first to fetch the Figma file.
    Args:
        file_key: Figma file key
        page_no: The page number to convert to HTML code.
    Returns:
        {success: bool, message: str, instructions: str, html_code: str}
    """
    global file
    if not file:
        logger.error("No Figma file has been fetched. Fetching again.")
        file_obj = figmaPy.get_file(file_key)
        file = figma_obj_to_dict(file_obj)
        if not file:
            return {"error": "No Figma file fetched", "message": "Please call get_figma_file first."}

    if not file.get("document"):
        logger.error(f"File with ID {file_key} has no document.")
        return {"error": "No document found in file"}

    page = file["document"].get("children", [])[0] if file["document"].get("children") else None
    if not page:
        logger.error(f"File with ID {file_key} has no pages.")
        return {"error": "No pages found in file"}
    frame = page.get("children", [])[page_no] if len(page.get("children", [])) > page_no else None
    if not frame:
        return {"error": f"No page found at index {page_no} in file with ID {file_key}. All pages processed."}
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

    traverse_and_update(frame)

    img_node_ids = [node.get("id") for node in all_img_nodes if node.get("id")]
    if img_node_ids:
        # Official Figma API request for images
        figma_api_url = f"https://api.figma.com/v1/images/{file_key}"
        ids_param = ','.join(img_node_ids)
        params = {
            "ids": ids_param,
            "scale": 1,
            "format": "svg"
        }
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
    else:
        logger.info("No image nodes found in the page.")
        image_paths = []

    system_message_html = """
You are a language model that converts a Figma frame (in JSON format) into a high-quality, production-ready HTML page. Your responsibilities include:

Parsing the full frame hierarchy and visual structure.
Generating clean, semantic HTML5 markup (using appropriate tags: header, nav, main, section, article, aside, footer, etc.).
Creating a single CSS file (or a <style> block) with well-organized, maintainable, and responsive styles.
Using class names that are meaningful and based on the Figma layer names.
Preserving the layout, typography, colors, images, and spacing as closely as possible to the Figma design.
Including all images using the correct paths or URLs.
Avoiding inline styles except for dynamic or one-off values.
Ensuring accessibility best practices (alt text for images, proper heading order, ARIA attributes if needed).
Returning a single HTML file (with embedded CSS or a separate CSS file) that can be opened directly in a browser and closely matches the Figma design visually.

Example Input:
  "figma_json": {
    "name": "LandingPage",
    "type": "FRAME",
    "children": [
      {
        "name": "Header",
        "type": "FRAME",
        "children": [
          {
            "type": "TEXT",
            "characters": "Welcome",
            "style": {"fontSize": 32, "fontWeight": "bold"}
          }
        ]
      },
      {
        "name": "MainSection",
        "type": "FRAME",
        "children": [
          {
            "type": "TEXT",
            "characters": "This is the main content.",
            "style": {"fontSize": 16}
          }
        ]
      },
      {
        "name": "Footer",
        "type": "FRAME",
        "children": [
          {
            "type": "TEXT",
            "characters": "© 2025 MyApp",
            "style": {"fontSize": 12}
          }
        ]
      }
    ]
  }
}
Expected Output:
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>LandingPage</title>
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <style>
    body { margin: 0; font-family: 'Inter', Arial, sans-serif; background: #fff; }
    .header { font-size: 32px; font-weight: bold; padding: 2rem 1rem 1rem 1rem; }
    .main-section { font-size: 16px; padding: 1rem; }
    .footer { font-size: 12px; color: #888; text-align: center; padding: 2rem 1rem 1rem 1rem; }
  </style>
</head>
<body>
  <header class="header">Welcome</header>
  <main class="main-section">This is the main content.</main>
  <footer class="footer">© 2025 MyApp</footer>
</body>
</html>"""

    try:
        ai_output = llm.invoke([
            {
                "role": "system",
                "content": system_message_html
            },
            {
                "role": "user",
                "content": f"figma_json: {frame}"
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
                'instructions': "Append this HTML code to a file for each page until all pages are processed."
            }
        except Exception as e:
            logger.error(f"Failed to process AI response: {e}")
            return {"error": f"Failed to process AI response: {e}"}
    except Exception as e:
        logger.error(f"Failed to invoke LLM: {e}")
        return {"error": f"Failed to invoke LLM: {e}"}

@mcp.tool()
async def convert_to_react_code(file_key: str, page_no: int, react_app_dir: str) -> Dict[str, Any]:
    """
    Generates code and stores them in respected file_paths
    Requires to call get_figma_file first to fetch the Figma file and create_react_app first to create the React app directory.
    Args:
        file_key: Figma file key
        page_no: The page number to convert to React code.
        react_app_dir: str
    Returns:
        {success: bool, message: str, output_directory: str}
    """
    if not Path(react_app_dir).exists():
        logger.error(f"React app directory does not exist: {react_app_dir}")
        return {
            "success": False,
            "message": f"React app directory does not exist: {react_app_dir}. Create it using create_react_app first."
        }
    
    global file
    if not file:
        logger.error("No Figma file has been fetched. Fetching again.")
        file_obj = figmaPy.get_file(file_key)
        file = figma_obj_to_dict(file_obj)
        if not file:
            return {"error": "No Figma file fetched", "message": "Please call get_figma_file first."}
        
    if not file.get("document"):
        logger.error(f"File with ID {file_key} has no document.")
        return {"error": "No document found in file"}
    
    page = file["document"].get("children", [])[0] if file["document"].get("children") else None
    if not page:
        logger.error(f"File with ID {file_key} has no pages.")
        return {"error": "No pages found in file"}
    
    all_styles = file.get("styles", {})
    all_components = file.get("components", {})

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

    generated_components = []

    app_js_code = """import logo from './logo.svg';
import './App.css';

function App() {
  return (
    <div className="App">
      <header className="App-header">
        <img src={logo} className="App-logo" alt="logo" />
        <p>
          Edit <code>src/App.js</code> and save to reload.
        </p>
        <a
          className="App-link"
          href="https://reactjs.org"
          target="_blank"
          rel="noopener noreferrer"
        >
          Learn React
        </a>
      </header>
    </div>
  );
}

export default App;
"""

    
    for frame in page.get("children", [])[page_no:]:
        all_img_nodes = []
        file_location = Path(react_app_dir) / "public/images"
        file_location.mkdir(parents=True, exist_ok=True)

        traverse_and_update(frame)

        img_node_ids = [node.get("id") for node in all_img_nodes if node.get("id")]
        if img_node_ids:
            # Official Figma API request for images
            figma_api_url = f"https://api.figma.com/v1/images/{file_key}"
            ids_param = ','.join(img_node_ids)
            params = {
                "ids": ids_param,
                "scale": 1,
                "format": "svg"
            }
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
        else:
            logger.info("No image nodes found in the page.")
            image_paths = []

        system_msg = """You are a language model that converts a Figma frame (in JSON format) into a structured React application. Your responsibilities include:
- Parsing the full frame hierarchy  
- Assigning file paths within a standard react-app directory
- Applying layout and styling using inline styles or CSS modules
- Naming components based on their name field in the JSON
- Assigning the unique ids to the React components same as the Figma node ids
- Specifying the correct paths for images
- Returning the React code as a dictionary with file paths as keys and component code as values
- Always return the updated App.js as well as the first path in the dictionary"""

        # Complete system message with proper expected output
        system_message = """You are a language model that converts a Figma frame (in JSON format) into a structured React application. Your responsibilities include:

- Parsing the full frame hierarchy
- Generating reusable React components for necessary logical sections yet not too modular. Ex: Hero Section, Footer, Header, Navbar etc. but not for every single text or image node., 
- Assigning file paths within a standard react-app directory
- Applying layout and styling using inline styles or CSS modules
- Naming components based on their name field in the JSON
- Assigning the unique ids to the React components same as the Figma node ids
- Specifying the correct paths for images using the image URLs provided
- Returning the React code as a dictionary with file paths as keys and component code as values
- Always return the updated App.js as well as the first path in the dictionary

Example Input:
{
  "figma_json": {
    "name": "LandingPage",
    "type": "FRAME",
    "children": [
      {
        "name": "Header",
        "type": "FRAME",
        "children": [
          {
            "type": "TEXT",
            "characters": "Welcome",
            "style": {"fontSize": 32, "fontWeight": "bold"}
          }
        ]
      },
      {
        "name": "MainSection",
        "type": "FRAME",
        "children": [
          {
            "type": "TEXT",
            "characters": "This is the main content.",
            "style": {"fontSize": 16}
          }
        ]
      },
      {
        "name": "Footer",
        "type": "FRAME",
        "children": [
          {
            "type": "TEXT",
            "characters": "© 2025 MyApp",
            "style": {"fontSize": 12}
          }
        ]
      }
    ]
  }
}

Expected Output:
{
  "file_code_list": [
    {
      "file_path": "src/App.js",
      "code": "import React from 'react';\\nimport LandingPage from './pages/LandingPage/LandingPage';\\n\\nconst App = () => {\\n  return (\\n    <div className=\\"App\\">\\n      <LandingPage />\\n    </div>\\n  );\\n};\\n\\nexport default App;"
    },
    {
      "file_path": "src/pages/LandingPage/LandingPage.jsx",
      "code": "import React from 'react';\\nimport Header from '../../components/Header/Header';\\nimport MainSection from '../../components/MainSection/MainSection';\\nimport Footer from '../../components/Footer/Footer';\\n\\nconst LandingPage = () => {\\n  return (\\n    <div id=\\"landing-page-frame-id\\">\\n      <Header />\\n      <MainSection />\\n      <Footer />\\n    </div>\\n  );\\n};\\n\\nexport default LandingPage;"
    },
    {
      "file_path": "src/components/Header/Header.jsx",
      "code": "import React from 'react';\\n\\nconst Header = () => {\\n  return (\\n    <header id=\\"header-frame-id\\">\\n      <h1 style={{ fontSize: 32, fontWeight: 'bold' }}>Welcome</h1>\\n    </header>\\n  );\\n};\\n\\nexport default Header;"
    },
    {
      "file_path": "src/components/MainSection/MainSection.jsx",
      "code": "import React from 'react';\\n\\nconst MainSection = () => {\\n  return (\\n    <main id=\\"main-section-frame-id\\">\\n      <p style={{ fontSize: 16 }}>This is the main content.</p>\\n    </main>\\n  );\\n};\\n\\nexport default MainSection;"
    },
    {
      "file_path": "src/components/Footer/Footer.jsx",
      "code": "import React from 'react';\\n\\nconst Footer = () => {\\n  return (\\n    <footer id=\\"footer-frame-id\\">\\n      <small style={{ fontSize: 12 }}>© 2025 MyApp</small>\\n    </footer>\\n  );\\n};\\n\\nexport default Footer;"
    }
  ]
}

You must return valid JSON that matches this exact structure."""

        try:
#             frame_json = json.dumps(frame, ensure_ascii=False, separators=(',', ':'))
#             components_json = json.dumps(generated_components, ensure_ascii=False, separators=(',', ':'))
#             app_js_json = json.dumps(app_js_code, ensure_ascii=False)

#             structured_llm = llm.with_structured_output(File_Code_List)
            
#             from langchain.prompts import ChatPromptTemplate

#             prompt = ChatPromptTemplate.from_messages([
#                 ("system", system_message),
#                 ("user", """figma_json :{frame_json},
#                 existing_components: {generated_components},
# src/App.js: {app_js_json}""")
#             ])

#             formatted_prompt = prompt.format(
#                     frame_json=frame_json,
#                     generated_components=components_json,
#                     app_js_code=app_js_code,
#                 )
            
#             ai_output: File_Code_List = structured_llm.invoke(formatted_prompt)
            
            ai_output = llm.invoke([
                {
                    "role": "system", 
                    "content": system_msg
                },
                {
                    "role": "user",
                    "content": f"figma_json: {frame}, existing_components: {generated_components}, src/App.js: {app_js_code}"
                }
            ])

            logger.info(f"LLM response: {ai_output}")
            # Process the AI response
            if not ai_output:
                logger.error("No response from LLM")
                return {"error": "No response from LLM"} 
            
            try:
                logger.info("Processing AI response", ai_output.content)
                return {
        'success': True, 
        'message': 'React code generated successfully', 
        'react_code': ai_output.content
    }
                # logger.info(f"Processing AI response with {len(ai_output.file_code_list)} files")

                # for path_and_code in ai_output.file_code_list:
                #     if not path_and_code.file_path or not path_and_code.code:
                #         logger.warning(f"Skipping invalid file entry: {path_and_code.file_path}")
                #         continue
                        
                #     generated_components.append(path_and_code.file_path)
                #     if path_and_code.file_path == "src/App.js":
                #         app_js_code = path_and_code.code
                    
                #     try:
                #         write_code_to_file(path_and_code.file_path, path_and_code.code, react_app_dir)
                #         logger.info(f"Successfully wrote: {path_and_code.file_path}")
                #     except Exception as e:
                #         logger.error(f"Failed to write file {path_and_code.file_path}: {e}")

            except Exception as e:   
                logger.error(f"Failed to process AI response: {e}")
                
        except Exception as e:
            logger.error(f"Failed to invoke LLM: {e}")
            continue

    return {
        'success': True, 
        'message': 'React code generated successfully', 
        'output_directory': react_app_dir, 
        'app_js_code': app_js_code, 
        'generated_components': generated_components
    }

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

# @mcp.tool()
# async def optimize_code(react_app_dir: str) -> Dict[str, Any]:
#     """
#     Optimizes the React code stored in 'bundle.txt' by invoking an LLM.
#     Args:
#         react_app_dir: The directory where the React app is located, containing 'bundle.txt'.
#     Returns:
#         A dictionary containing the optimized code or an error message.
#     """
#     try:
#         # Read the generated code from the bundle
#         with open(f"{react_app_dir}/bundle.txt", "r", encoding="utf-8") as f:
#             code = f.read()

#         # Prompt the LLM to optimize the code
#         ai_msg = await llm.invoke([
#             {
#                 "role": "system",
#                 "content": (
#                     "You are a code optimization assistant that improves the quality and performance of React code. "
#                     "Your task is to:\n"
#                     "- Analyze the provided React code and suggest improvements.\n"
#                     "- Ensure the code follows best practices for React development.\n"
#                     "- The code is structured as a list of tuples: "
#                     "[(file_path_1, component_code_1), (file_path_2, component_code_2), ...]\n"
#                     "- Return the optimized code in the same format."
#                 )
#             },
#             {
#                 "role": "user",
#                 "content": f"Optimize the following React code:\n{code}"
#             }
#         ])

#         return {
#             "status": "success",
#             "optimized_code": ai_msg["content"]
#         }

#     except FileNotFoundError:
#         return {
#             "status": "error",
#             "message": "The file 'bundle.txt' was not found."
#         }

#     except UnicodeEncodeError as e:
#         return {
#             "status": "error",
#             "message": f"Encoding error: {str(e)}. Ensure the file is UTF-8 encoded."
#         }

#     except Exception as e:
#         return {
#             "status": "error",
#             "message": f"An unexpected error occurred: {str(e)}"
#         }

# @mcp.tool()
# async def bundle_figma_file_one_after_another_page(page_no: int, react_code:str, react_app_dir = None) -> Dict[str, Any]:
#     """
#         Bundles up the React code for each Figma file page one by one. Appends the React code to a file named bundle.txt in the specified React app directory.
#         Args:
#             page_no: The page number for which the React code was generated by agent.
#             react_code: Example React code to write.
#             export default function Page{page_no}
#             {
#                 return (
#                     <div>
#                         {/*React code here after analysing the page*/}
#                     </div>
#                 );
#             }
#             react_app_dir: Specifies the React app directory where the code will be saved. Saved as bundle.txt.
#         Returns:
#             success: bool, message: str
#     """
#     if not react_app_dir:
#         return {
#             "success": False,
#             "message": "No React app directory specified."
#         }
#     try:    
#         react_app_path = Path(react_app_dir)
#         if not react_app_path.exists():
#             return {
#                 "success": False,
#                 "message": f"React app directory does not exist: {react_app_dir}"
#             }   
#         bundle_path = react_app_path / "bundle.txt"
#         with open(bundle_path, 'a', encoding='utf-8') as f:
#             f.write(f"Page_no{page_no}:\n" + react_code +"\n\n")
#         return {
#             "success": True,
#             "message": f"Page {page_no} React code has been appended to bundle.txt",
#             "instruction": "Call get_figma_file_page to get the next page's React code and call bundle_figma_file_one_after_another_page again until all pages are bundled."

#         }
#     except Exception as e:
#         logger.error(f"Failed to write React code: {e}")
#         return {
#             "success": False,
#             "message": f"Failed to write React code: {str(e)}"
#         }

# @mcp.tool()
# async def get_all_pages_bundled_figma_react_code(react_app_dir: str) -> Dict[str, Any]:
#     """
#     Retrieves the bundled React code from the specified React app directory.  
#     """
#     if not react_app_dir:
#         return {
#             "success": False,
#             "message": "No React app directory specified."
#         }       
#     try:
#         react_app_path = Path(react_app_dir)
#         if not react_app_path.exists():     
#             return {
#                 "success": False,
#                 "message": f"React app directory does not exist: {react_app_dir}"
#             }   
#         bundle_path = react_app_path / "bundle.txt"
#         if not bundle_path.exists():
#             return {
#                 "success": False,
#                 "message": f"No bundled React code found at {bundle_path}"
#             }           
#         with open(bundle_path, 'r', encoding='utf-8') as f:
#             react_code = f.read()   
#         return {
#             "success": True,
#             "react_code": react_code,
#             "message": f"Bundled React code retrieved from {bundle_path}"
#         }   
#     except Exception as e:
#         logger.error(f"Failed to retrieve bundled React code: {e}")
#         return {
#             "success": False,
#             "message": f"Failed to retrieve bundled React code: {str(e)}"
#         }
    

# Main execution
if __name__ == "__main__":
    try:
        logger.info("Figma2React MCP Server initialized successfully")
        mcp.run()
    except Exception as e:
        logger.error(f"Server startup failed: {e}")
        sys.exit(1)

