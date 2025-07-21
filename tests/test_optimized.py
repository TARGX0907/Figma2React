#!/usr/bin/env python3
"""
Test the optimized single-traversal Figma converter
"""
import asyncio
import time
from main import FigmaConverter

async def test_optimized_converter():
    """Test the single-traversal optimization"""
    figma_url = "https://www.figma.com/design/VTbVY17TlZQdX7WBU1Lz1a/Parkaway?t=1H382hGPYdDFD0kF-0"
    output_file = "parkaway_optimized.json"
    
    print("🚀 Testing optimized single-traversal Figma converter...")
    print(f"📎 URL: {figma_url}")
    print(f"💾 Output: {output_file}")
    print()
    
    try:
        # Initialize converter
        converter = FigmaConverter()
        print("✅ Converter initialized")
        
        # Time the conversion
        start_time = time.time()
        result = await converter.convert_to_json(figma_url, output_file)
        end_time = time.time()
        
        if "error" in result:
            print(f"❌ Error: {result['error']}")
            return False
        
        # Print performance and results
        processing_time = end_time - start_time
        print(f"⚡ Processing time: {processing_time:.2f} seconds")
        print()
        print("✅ Conversion completed successfully!")
        print(f"📄 File name: {result['metadata']['name']}")
        print(f"🔧 Components: {len(result['components'])}")
        print(f"📝 Text nodes: {len(result['textNodes'])}")
        print(f"🖼️  Frame nodes: {len(result['frameNodes'])}")
        print(f"🎨 Total styled nodes: {len(result['allNodeStyles'])}")
        print(f"📚 Text styles: {len(result['documentStyles']['textStyles'])}")
        print(f"🌈 Color styles: {len(result['documentStyles']['colorStyles'])}")
        print(f"✨ Effect styles: {len(result['documentStyles']['effectStyles'])}")
        print(f"💾 Saved to: {output_file}")
        
        return True
        
    except Exception as e:
        print(f"❌ Unexpected error: {str(e)}")
        return False

if __name__ == "__main__":
    success = asyncio.run(test_optimized_converter())
    print(f"\n{'🎉 Success!' if success else '💥 Failed!'}")
