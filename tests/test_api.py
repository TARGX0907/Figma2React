#!/usr/bin/env python3
"""
Quick test to check Figma API access and resource cleanup
"""
import asyncio
import os
import httpx
from dotenv import load_dotenv

load_dotenv()

async def test_figma_access():
    """Test basic Figma API access"""
    token = os.getenv("FIGMA_TOKEN")
    if not token:
        print("❌ No FIGMA_TOKEN found")
        return False
    
    print(f"✅ Token found: {token[:8]}...{token[-4:]}")
    
    # Extract file key from your URL
    file_key = "VTbVY17TlZQdX7WBU1Lz1a"
    api_url = f"https://api.figma.com/v1/files/{file_key}"
    
    headers = {
        "X-Figma-Token": token,
        "Content-Type": "application/json"
    }
    
    print(f"🔗 Testing API access to: {api_url}")
    
    try:
        # Test with timeout and proper resource cleanup
        async with httpx.AsyncClient(timeout=10.0) as client:
            print("📡 Making API request...")
            response = await client.get(api_url, headers=headers)
            print(f"📊 Response status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Success! File name: {data.get('name', 'Unknown')}")
                print(f"📈 Document nodes: {len(data.get('document', {}).get('children', []))}")
                return True
            elif response.status_code == 403:
                print("❌ Access denied - check if file is public or token has permission")
                return False
            elif response.status_code == 404:
                print("❌ File not found - check URL")
                return False
            else:
                print(f"❌ HTTP error: {response.status_code}")
                print(f"Response: {response.text[:200]}")
                return False
                
    except httpx.TimeoutException:
        print("❌ Request timed out")
        return False
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

if __name__ == "__main__":
    success = asyncio.run(test_figma_access())
    print(f"\n{'✅ Test passed' if success else '❌ Test failed'}")
