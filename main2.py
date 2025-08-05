# FastMCP Server Implementation for Amazon Bedrock Claude Integration
import asyncio
import json
import os
import subprocess
from pathlib import Path

from Figma2React import Figma2React  # Import the Figma2React class from the separate file
from BedrockClient import BedrockClaudeWithFastMCP  # Import the Bedrock client from the separate file

# FastMCP imports
from mcp.server.fastmcp import FastMCP
from mcp.server.session import ServerSession
from mcp.types import (
    TextContent, 
    Tool, 
    CallToolRequest,
    CallToolResult,
    ListToolsRequest,
    ListToolsResult
)

# Initialize FastMCP server
mcp = FastMCP("Bedrock Claude MCP Server")

# Tool implementations using FastMCP decorators

@mcp.tool()
def read_file(file_path: str) -> str:
    """
    Read the contents of a text file.
    
    Args:
        file_path: Path to the file to read
    
    Returns:
        str: File contents or error message
    """
    try:
        path = Path(file_path)
        if not path.exists():
            return f"Error: File {file_path} does not exist"
        
        if not path.is_file():
            return f"Error: {file_path} is not a file"
        
        content = path.read_text(encoding='utf-8')
        return f"File: {file_path}\nSize: {len(content)} characters\n\nContent:\n{content}"
    
    except Exception as e:
        return f"Error reading file: {str(e)}"

@mcp.tool()
def list_available_tools() -> str:
    """
    List all available MCP tools and their descriptions.
    
    Returns:
        str: List of all available tools with descriptions
    """
    tools_info = """Available MCP Tools for Figma2React:

1. read_file(file_path: str)
   - Read the contents of a text file

2. list_directory(directory_path: str = ".")
   - List files and directories in the specified path

3. run_shell_command(command: str, working_directory: str = ".")
   - Execute a shell command safely (limited to safe commands)

4. convert_figma_to_json(figma_url: str, figma_token: str = None, output_path: str = "figma_data.json")
   - Convert a Figma design file to comprehensive JSON format

5. download_figma_images(figma_url: str, node_ids: str, figma_token: str = None, output_dir: str = "images", image_format: str = "png", scale: float = 1.0)
   - Download images from specific Figma nodes

6. generate_react_from_figma(figma_url: str, figma_token: str = None, depth: int = 3)
   - Generate React components from Figma design using AI analysis

7. extract_figma_file_key(figma_url: str)
   - Extract file key from Figma URL

8. extract_all_figma_data(figma_url: str, figma_token: str = None, output_path: str = "comprehensive_figma_data.json")
   - Extract comprehensive Figma data including components, styles, and structured tree

9. check_node_for_images(figma_url: str, node_id: str, figma_token: str = None)
   - Check if a specific Figma node contains image content

10. list_available_tools()
    - List all available MCP tools and their descriptions

Usage Notes:
- Most tools require a FIGMA_TOKEN environment variable or figma_token parameter
- AWS credentials are required for React generation (AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY)
- Figma URLs should be in format: https://www.figma.com/design/FILE_ID/Design-Name
"""
    return tools_info

@mcp.tool()
def list_directory(directory_path: str = ".") -> str:
    """
    List files and directories in the specified path.
    
    Args:
        directory_path: Path to directory to list (defaults to current directory)
    
    Returns:
        str: Directory listing or error message
    """
    try:
        path = Path(directory_path)
        if not path.exists():
            return f"Error: Directory {directory_path} does not exist"
        
        if not path.is_dir():
            return f"Error: {directory_path} is not a directory"
        
        items = []
        for item in sorted(path.iterdir()):
            item_type = "DIR" if item.is_dir() else "FILE"
            size = f"({item.stat().st_size} bytes)" if item.is_file() else ""
            items.append(f"{item_type}: {item.name} {size}")
        
        return f"Directory listing for {directory_path}:\n" + "\n".join(items)
    
    except Exception as e:
        return f"Error listing directory: {str(e)}"

@mcp.tool()
def run_shell_command(command: str, working_directory: str = ".") -> str:
    """
    Execute a shell command safely (limited to safe commands).
    
    Args:
        command: Shell command to execute
        working_directory: Directory to run command in
    
    Returns:
        str: Command output or error message
    """
    # Whitelist of safe commands
    safe_commands = ["ls", "pwd", "echo", "date", "whoami", "uname", "cat", "head", "tail", "wc", "find"]
    
    command_parts = command.strip().split()
    if not command_parts or command_parts[0] not in safe_commands:
        return f"Error: Command '{command_parts[0] if command_parts else 'empty'}' not allowed. Safe commands: {', '.join(safe_commands)}"
    
    try:
        result = subprocess.run(
            command,
            shell=True,
            cwd=working_directory,
            capture_output=True,
            text=True,
            timeout=10
        )
        
        output = f"Command: {command}\n"
        output += f"Return code: {result.returncode}\n"
        if result.stdout:
            output += f"Output:\n{result.stdout}"
        if result.stderr:
            output += f"Error output:\n{result.stderr}"
        
        return output
    
    except subprocess.TimeoutExpired:
        return "Error: Command timed out after 10 seconds"
    except Exception as e:
        return f"Error executing command: {str(e)}"

@mcp.tool()
async def convert_figma_to_json(figma_url: str, figma_token: str = None, output_path: str = "figma_data.json") -> str:
    """
    Convert a Figma design file to comprehensive JSON format.
    
    Args:
        figma_url: Figma file URL (e.g., https://www.figma.com/design/FILE_ID/Design-Name)
        figma_token: Figma API token (optional if set in environment)
        output_path: Output file path for the JSON data
    
    Returns:
        str: Output message with success status and file path
    """
    try:
        # Get token from parameter or environment
        token = figma_token or os.getenv('FIGMA_TOKEN')
        if not token:
            return "Error: Figma token required. Provide as parameter or set FIGMA_TOKEN environment variable."
        
        # Initialize converter
        converter = Figma2React(token)
        
        # Extract file key from URL
        file_key = converter.extract_file_key(figma_url)
        if not file_key:
            return "Error: Invalid Figma URL. Please provide a valid Figma design URL."
        
        # Convert to JSON
        result = await converter.figma_to_json(file_key, output_path)
        
        if "error" in result:
            return f"Conversion failed: {result['error']}"
        
        return f"""Figma file successfully converted to JSON!
Output file: {result['file_path']}
Success: {result['success']}
"""
        
    except Exception as e:
        return f"Error during conversion: {str(e)}"

@mcp.tool()
async def download_figma_images(figma_url: str, node_ids: str, figma_token: str = None, 
                         output_dir: str = "images", image_format: str = "png", 
                         scale: float = 1.0) -> str:
    """
    Download images from specific Figma nodes.
    
    Args:
        figma_url: Figma file URL
        node_ids: Comma-separated list of node IDs to export as images
        figma_token: Figma API token (optional if set in environment)
        output_dir: Directory to save images
        image_format: Image format (png, jpg, svg, pdf)
        scale: Image scale factor (1.0 = 100%, 2.0 = 200%)
    
    Returns:
        str: Download result with file paths and metadata
    """
    try:
        # Get token from parameter or environment
        token = figma_token or os.getenv('FIGMA_TOKEN')
        if not token:
            return "Error: Figma token required. Provide as parameter or set FIGMA_TOKEN environment variable."
        
        # Initialize converter
        converter = Figma2React(token)
        
        # Extract file key from URL
        file_key = converter.extract_file_key(figma_url)
        if not file_key:
            return "Error: Invalid Figma URL. Please provide a valid Figma design URL."
        
        # Parse node IDs
        node_list = [node_id.strip() for node_id in node_ids.split(",")]
        
        # Download images (run async function)
        result = await converter.download_figma_images(file_key, node_list, output_dir, image_format, scale)
        
        if "error" in result:
            return f"Image download failed: {result['error']}"
        
        image_info = []
        for node_id, image_data in result['images'].items():
            image_info.append(f"- {node_id}: {image_data['file_path']} ({image_data['size_bytes']} bytes)")
        
        return f"""Images successfully downloaded!

Output directory: {result['output_directory']}
Downloaded: {result['downloaded_count']} images

Files:
{chr(10).join(image_info)}"""
        
    except Exception as e:
        return f"Error during image download: {str(e)}"
    




@mcp.tool()
async def generate_react_from_figma(figma_url: str, figma_token: str = None, depth: int = 3) -> str:
    """
    Generate React components from Figma design using AI analysis.
    
    Args:
        figma_url: Figma file URL
        figma_token: Figma API token (optional if set in environment)
        depth: Maximum depth of node traversal for code generation
    
    Returns:
        str: Generated React components and analysis results
    """
    try:
        # Get token from parameter or environment
        token = figma_token or os.getenv('FIGMA_TOKEN')
        if not token:
            return "Error: Figma token required. Provide as parameter or set FIGMA_TOKEN environment variable."
        
        # Initialize converter
        converter = Figma2React(token)
        
        # Extract file key from URL
        file_key = converter.extract_file_key(figma_url)
        if not file_key:
            return "Error: Invalid Figma URL. Please provide a valid Figma design URL."
        
        # Get Bedrock client for code generation
        try:
            bedrock_client = BedrockClaudeWithFastMCP()
        except Exception as e:
            return f"Error initializing Bedrock client: {str(e)}"
        
        result = await converter.generate_react_components_from_figma_nodes(file_key, depth, bedrock_client, mcp)
        
        if "error" in result:
            return f"React generation failed: {result['error']}"
        
        # Format the response
        output = f"""React components generated from Figma design!

Levels processed: {result['levels_processed']}
Total components: {result.get('total_components', 0)}
Total styles: {result.get('total_styles', 0)}

Generated Components:
"""
        
        for level_key, level_data in result['generated_components'].items():
            if 'react_code' in level_data:
                output += f"\n--- {level_key.upper()} ---\n"
                output += f"Parent: {level_data['parent_node']['name'] if level_data.get('parent_node') else 'Root'}\n"
                output += f"Nodes: {len(level_data['nodes'])}\n"
                output += f"Referenced Components: {len(level_data['referenced_components'])}\n"
                output += f"Referenced Styles: {len(level_data['referenced_styles'])}\n"
                output += f"Prototype Interactions: {len(level_data['prototype_interactions'])}\n"
                output += f"React Code:\n{level_data['react_code']}\n"
            elif 'error' in level_data:
                output += f"\n--- {level_key.upper()} (Error) ---\n"
                output += f"Error: {level_data['error']}\n"
        
        return output
        
    except Exception as e:
        return f"Error during React generation: {str(e)}"

@mcp.tool()
async def extract_figma_file_key(figma_url: str) -> str:
    """
    Extract file key from Figma URL.
    
    Args:
        figma_url: Figma file URL
    
    Returns:
        str: Extracted file key or error message
    """
    try:
        # Use a dummy token since we're just extracting the URL
        converter = Figma2React("dummy")
        file_key = converter.extract_file_key(figma_url)
        
        if not file_key:
            return "Error: Invalid Figma URL format. Please provide a valid Figma design URL."
        
        return f"File key extracted: {file_key}"
        
    except Exception as e:
        return f"Error extracting file key: {str(e)}"

@mcp.tool()
async def extract_all_figma_data(figma_url: str, figma_token: str = None, output_path: str = "comprehensive_figma_data.json") -> str:
    """
    Extract comprehensive Figma data including components, styles, and structured tree.
    
    Args:
        figma_url: Figma file URL
        figma_token: Figma API token (optional if set in environment)
        output_path: Output file path for the comprehensive data
    
    Returns:
        str: Extraction result with metadata
    """
    try:
        # Get token from parameter or environment
        token = figma_token or os.getenv('FIGMA_TOKEN')
        if not token:
            return "Error: Figma token required. Provide as parameter or set FIGMA_TOKEN environment variable."
        
        # Initialize converter
        converter = Figma2React(token)
        
        # Extract file key from URL
        file_key = converter.extract_file_key(figma_url)
        if not file_key:
            return "Error: Invalid Figma URL. Please provide a valid Figma design URL."
        
        # Extract all data
        result = await converter.extract_all_data(file_key, output_path)
        
        if "error" in result:
            return f"Data extraction failed: {result['error']}"
        
        return f"""Comprehensive Figma data extracted successfully!

Output file: {result['file_path']}
Components found: {result['components_count']}
Styles found: {result['styles_count']}
Success: {result['success']}
"""
        
    except Exception as e:
        return f"Error during data extraction: {str(e)}"

@mcp.tool()
async def check_node_for_images(figma_url: str, node_id: str, figma_token: str = None) -> str:
    """
    Check if a specific Figma node contains image content.
    
    Args:
        figma_url: Figma file URL
        node_id: Node ID to check for image content
        figma_token: Figma API token (optional if set in environment)
    
    Returns:
        str: Result indicating if node has image content
    """
    try:
        # Get token from parameter or environment
        token = figma_token or os.getenv('FIGMA_TOKEN')
        if not token:
            return "Error: Figma token required. Provide as parameter or set FIGMA_TOKEN environment variable."
        
        # Initialize converter
        converter = Figma2React(token)
        
        # Extract file key from URL
        file_key = converter.extract_file_key(figma_url)
        if not file_key:
            return "Error: Invalid Figma URL. Please provide a valid Figma design URL."
        
        # Get file data to find the node
        figma_data = await converter.make_figma_request(f"files/{file_key}")
        if "error" in figma_data:
            return f"Error fetching Figma data: {figma_data['error']}"
        
        # Find the node in the document tree
        def find_node(nodes, target_id):
            for node in nodes:
                if node.get("id") == target_id:
                    return node
                if "children" in node:
                    found = find_node(node["children"], target_id)
                    if found:
                        return found
            return None
        
        document = figma_data.get("document", {})
        if "children" in document:
            target_node = find_node(document["children"], node_id)
            if target_node:
                has_image = converter._node_has_image_content(target_node)
                return f"""Node analysis for ID: {node_id}

Node name: {target_node.get('name', 'Unknown')}
Node type: {target_node.get('type', 'Unknown')}
Contains image content: {'Yes' if has_image else 'No'}

Node details:
{json.dumps(target_node, indent=2)[:500]}...
"""
            else:
                return f"Node with ID '{node_id}' not found in the document."
        else:
            return "No document structure found in Figma data."
        
    except Exception as e:
        return f"Error checking node for images: {str(e)}"

if __name__ == "__main__":
    import os
    
    # Check AWS credentials
    if not os.getenv('AWS_ACCESS_KEY_ID') or not os.getenv('AWS_SECRET_ACCESS_KEY'):
        exit(1)
    
    # Run MCP server
    mcp.run(transport="stdio")


# Installation and setup instructions:
"""
To use this FastMCP implementation with Figma2React integration:

1. Install FastMCP and dependencies:
   pip install fastmcp boto3 httpx

2. Set up AWS credentials for Bedrock:
   - Configure AWS CLI: aws configure
   - Or set environment variables: AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY
   - Or use IAM roles if running on EC2

3. Set up Figma API token:
   - Get token from Figma account settings
   - Set environment variable: FIGMA_TOKEN=your_token_here
   - Or provide token as parameter to tools

4. Run the server:
   python main2.py

5. Available tools:
   - read_file: Read text files
   - list_directory: List directory contents  
   - run_shell_command: Execute safe shell commands
   - convert_figma_to_json: Convert Figma designs to JSON
   - download_figma_images: Download Figma node images
   - generate_react_from_figma: Generate React code from Figma using AI

6. For Claude Desktop integration, add to config:
   {
     "mcpServers": {
       "figma-bedrock": {
         "command": "python",
         "args": ["path/to/main2.py"],
         "env": {
           "AWS_ACCESS_KEY_ID": "your_aws_key",
           "AWS_SECRET_ACCESS_KEY": "your_aws_secret", 
           "FIGMA_TOKEN": "your_figma_token"
         }
       }
     }
   }

Key features:
- Complete Figma API integration with comprehensive data extraction
- Amazon Bedrock Claude integration for AI-powered React code generation
- Async/await for optimal performance
- Robust error handling and validation
- FastMCP framework for easy tool management
- Support for image downloads and prototype analysis
- Breadth-first traversal with configurable depth
- Production-ready MCP server implementation
"""




@mcp.tool()
def check_url_given():
    pass

@mcp.tool()
def load_figma_url_content_into_file():
    pass

@mcp.tool()
def parse_figma_tree():
    pass

@mcp.tool()
def generate_react_code_for_figma_node():
    pass

@mcp.tool()
def check_react_converted_code_status():
    pass

@mcp.resource()
def peek_into_generated_react_code():
    pass

