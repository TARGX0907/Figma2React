#!/usr/bin/env python3
"""
Simple script to convert Figma design to JSON
"""
import asyncio
import sys
import os
from main import FigmaConverter

async def convert_figma():
    """Convert the Figma file to JSON"""
    figma_url = "https://www.figma.com/design/VTbVY17TlZQdX7WBU1Lz1a/Parkaway?t=1H382hGPYdDFD0kF-0"
    output_file = "parkaway_design.json"
    
    print("🚀 Starting Figma to JSON conversion...")
    print(f"📎 URL: {figma_url}")
    print(f"💾 Output: {output_file}")
    print()
    
    try:
        # Initialize converter
        converter = FigmaConverter()
        print("✅ Converter initialized successfully")
        
        # Convert to JSON
        result = await converter.convert_to_json(figma_url, output_file)
        
        if "error" in result:
            print(f"❌ Error: {result['error']}")
            return False
        
        # Print success info
        print("✅ Conversion completed successfully!")
        print(f"📄 File name: {result['metadata']['name']}")
        print(f"🔢 Components found: {len(result['components'])}")
        print(f"🎨 Text styles: {len(result['styles']['textStyles'])}")
        print(f"🌈 Color styles: {len(result['styles']['colorStyles'])}")
        print(f"✨ Effect styles: {len(result['styles']['effectStyles'])}")
        print(f"💾 Saved to: {output_file}")
        
        return True
        
    except Exception as e:
        print(f"❌ Unexpected error: {str(e)}")
        return False

if __name__ == "__main__":
    success = asyncio.run(convert_figma())
    sys.exit(0 if success else 1)
