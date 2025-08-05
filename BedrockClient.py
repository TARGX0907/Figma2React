import asyncio
import json
import os
import inspect
from typing import Dict, Any, List
import boto3

class BedrockClaudeWithFastMCP:
    def __init__(self):
        # Get AWS credentials from environment variables
        self.aws_access_key_id = os.getenv('AWS_ACCESS_KEY_ID')
        self.aws_secret_access_key = os.getenv('AWS_SECRET_ACCESS_KEY')
        self.aws_session_token = os.getenv('AWS_SESSION_TOKEN')
        self.region_name = os.getenv('AWS_REGION', 'us-east-1')  # Default to us-east-1
        
        if not self.aws_access_key_id or not self.aws_secret_access_key:
            error_msg = "AWS credentials not found! Set AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY environment variables."
            if self.aws_session_token:
                error_msg += " For temporary credentials, also ensure AWS_SESSION_TOKEN is set."
            raise ValueError(error_msg)
        
        # Create Bedrock client with explicit credentials
        self.bedrock = boto3.client(
            'bedrock-runtime',
            region_name=self.region_name,
            aws_access_key_id=self.aws_access_key_id,
            aws_secret_access_key=self.aws_secret_access_key,
            aws_session_token=self.aws_session_token if self.aws_session_token else None
        )
        self.model_id = os.getenv('AWS_MODEL_ID', 'anthropic.claude-3-haiku-20240307-v1:0')  # Default model
    
    def get_available_tools(self, mcp_instance) -> List[Dict[str, Any]]:
        """Get tools from FastMCP server"""
        tools = []
        
        # Get tools directly from FastMCP
        for tool_name, tool_info in mcp_instance._tool_manager._tools.items():
            # Extract schema from the tool function
            tools.append({
                "name": tool_name,
                "description": tool_info.description or "No description available",
                "input_schema": {
                    "type": "object",
                    "properties": self._extract_tool_properties(tool_info.fn),
                    "required": self._extract_required_params(tool_info.fn)
                }
            })
        
        return tools
    
    def _extract_tool_properties(self, func) -> Dict[str, Any]:
        """Extract parameter properties from function signature"""
        properties = {}
        sig = inspect.signature(func)
        
        for param_name, param in sig.parameters.items():
            param_type = "string"  # Default type
            if param.annotation == int:
                param_type = "integer"
            elif param.annotation == float:
                param_type = "number"
            elif param.annotation == bool:
                param_type = "boolean"
            
            properties[param_name] = {
                "type": param_type,
                "description": f"Parameter {param_name}"
            }
            
            # Add default value if available
            if param.default != inspect.Parameter.empty:
                properties[param_name]["default"] = param.default
        
        return properties
    
    def _extract_required_params(self, func) -> List[str]:
        """Extract required parameters from function signature"""
        required = []
        sig = inspect.signature(func)
        
        for param_name, param in sig.parameters.items():
            if param.default == inspect.Parameter.empty:
                required.append(param_name)
        
        return required
    
    async def call_tool(self, tool_name: str, arguments: Dict[str, Any], mcp_instance) -> str:
        """Call a FastMCP tool and return a safe, schema-compliant string result."""
        try:
            if tool_name not in mcp_instance._tool_manager._tools:
                return f"[Tool Error] Tool '{tool_name}' not found."

            tool_info = mcp_instance._tool_manager._tools[tool_name]
            result = tool_info.fn(**arguments)

            # Await if the result is a coroutine
            if asyncio.iscoroutine(result):
                result = await result

            return str(result)

        except Exception as e:
            # Return a stringified error message instead of a dict with 'error' key
            return f"[Tool Error] Exception while calling '{tool_name}': {str(e)}"
        


    async def chat_with_tools(self, message: str, mcp_instance, conversation_history: List[Dict] = None) -> str:
        """Chat with Claude using FastMCP tools"""
        if conversation_history is None:
            conversation_history = []
        
        # Get available tools
        available_tools = self.get_available_tools(mcp_instance)
        
        # Add user message
        conversation_history.append({"role": "user", "content": message})
        

        # Make request to Bedrock
        body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 4000,
            "messages": conversation_history,
            "tools": available_tools if available_tools else None
        }
        
        response = self.bedrock.invoke_model(
            modelId=self.model_id,
            body=json.dumps(body)
        )
        
        response_body = json.loads(response['body'].read())
        
        # Handle tool use
        if response_body.get('stop_reason') == 'tool_use':
            # Add Claude's response to history
            conversation_history.append({
                "role": "assistant",
                "content": response_body['content']
            })
            
            # Execute tools
            tool_results = []
            for content_block in response_body['content']:
                if content_block.get('type') == 'tool_use':
                    tool_result = await self.call_tool(
                        content_block['name'],
                        content_block['input'],
                        mcp_instance
                    )
                    
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": content_block['id'],
                        "content": tool_result
                    })
            
            # Add tool results to conversation
            if tool_results:
                conversation_history.append({
                    "role": "user",
                    "content": tool_results
                })
                
                # Get final response
                final_body = {
                    "anthropic_version": "bedrock-2023-05-31",
                    "max_tokens": 4000,
                    "messages": conversation_history,
                    "tools": available_tools if available_tools else None
                }
                
                final_response = self.bedrock.invoke_model(
                    modelId=self.model_id,
                    body=json.dumps(final_body)
                )
                
                final_response_body = json.loads(final_response['body'].read())
                return final_response_body['content'][0]['text']
        
        # Return direct response if no tools used
        return response_body['content'][0]['text']
