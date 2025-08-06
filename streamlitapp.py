import streamlit as st
import asyncio
import json
import os
import sys
from pathlib import Path
import tempfile
import zipfile
import shutil
from typing import Dict, Any, List
import pandas as pd
import time
import subprocess

# Add the current directory to Python path to import our MCP tools
sys.path.append(str(Path(__file__).parent))

# Import MCP client functionality
try:
    from main5 import (
        # File operations
        download_figma_design,
        write_to_file,
        read_from_file,
        delete_file,
        
        # React app creation
        create_react_app,
        get_project_structure,
        
        # Figma data processing
        get_page_index,
        get_figma_frame_details,
        get_frames_order,
        get_page_index,
        
        # Image handling
        download_figma_images,
        download_figma_frame_image_data,
        
        # Progress tracking
        store_progress,
        read_progress,
        
        # Embedding and analysis
        get_figma_frame_embedding,
        compare_frame_embeddings,
        
        # Code comparison
        compare_existing_code
    )
    MCP_AVAILABLE = True
except ImportError as e:
    st.error(f"Failed to import MCP tools: {e}")
    MCP_AVAILABLE = False

# Page configuration
st.set_page_config(
    page_title="Figma to React Converter",
    page_icon="🎨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Anima-like styling
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* Global dark theme */
    .stApp {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
        color: #ffffff;
        font-family: 'Inter', sans-serif;
    }
    
    /* Hide Streamlit default elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Main container styling */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1200px;
    }
    
    /* Hero section styling */
    .hero-section {
        text-align: center;
        padding: 4rem 0;
        margin-bottom: 3rem;
    }
    
    .hero-title {
        font-size: 3.5rem;
        font-weight: 600;
        color: #ffffff;
        margin-bottom: 1rem;
        line-height: 1.2;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    .hero-subtitle {
        font-size: 1.3rem;
        color: #a0a0a0;
        margin-bottom: 2rem;
        font-weight: 400;
    }
    
    /* Figma URL input container */
    .url-input-container {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 1.5rem;
        margin: 2rem 0;
        backdrop-filter: blur(10px);
    }
    
    /* Input field styling */
    .stTextInput > div > div > input {
        background: rgba(255, 255, 255, 0.1) !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        border-radius: 12px !important;
        color: #ffffff !important;
        font-size: 1.1rem !important;
        padding: 1rem !important;
        font-family: 'Inter', sans-serif !important;
    }
    
    .stTextInput > div > div > input::placeholder {
        color: #888 !important;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #667eea !important;
        box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.3) !important;
    }
    
    /* Button styling */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        border: none !important;
        border-radius: 12px !important;
        color: white !important;
        font-weight: 600 !important;
        font-size: 1.1rem !important;
        padding: 0.75rem 2rem !important;
        font-family: 'Inter', sans-serif !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3) !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.4) !important;
    }
    
    /* Technology selector buttons */
    .tech-selector {
        display: flex;
        gap: 1rem;
        margin: 2rem 0;
        justify-content: center;
        flex-wrap: wrap;
    }
    
    .tech-button {
        background: rgba(255, 255, 255, 0.1);
        border: 1px solid rgba(255, 255, 255, 0.2);
        border-radius: 8px;
        padding: 0.75rem 1.5rem;
        color: #ffffff;
        font-weight: 500;
        cursor: pointer;
        transition: all 0.3s ease;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    .tech-button.active {
        background: rgba(102, 126, 234, 0.3);
        border-color: #667eea;
    }
    
    /* Cards styling */
    .feature-card {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 2rem;
        margin: 1rem 0;
        backdrop-filter: blur(10px);
        transition: all 0.3s ease;
    }
    
    .feature-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
        border-color: rgba(102, 126, 234, 0.5);
    }
    
    .step-card {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-left: 4px solid #667eea;
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1rem 0;
        backdrop-filter: blur(10px);
    }
    
    .success-card {
        background: rgba(40, 167, 69, 0.1);
        border: 1px solid rgba(40, 167, 69, 0.3);
        border-radius: 12px;
        padding: 1rem 1.5rem;
        margin: 1rem 0;
        color: #4ade80;
        backdrop-filter: blur(10px);
    }
    
    .error-card {
        background: rgba(220, 53, 69, 0.1);
        border: 1px solid rgba(220, 53, 69, 0.3);
        border-radius: 12px;
        padding: 1rem 1.5rem;
        margin: 1rem 0;
        color: #f87171;
        backdrop-filter: blur(10px);
    }
    
    .metric-card {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 2rem;
        text-align: center;
        backdrop-filter: blur(10px);
        transition: all 0.3s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.2);
    }
    
    .metric-card h2 {
        color: #667eea;
        font-size: 2.5rem;
        font-weight: 700;
        margin: 0.5rem 0;
    }
    
    .metric-card h3 {
        color: #a0a0a0;
        font-size: 1rem;
        font-weight: 500;
        margin: 0;
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background: rgba(0, 0, 0, 0.3) !important;
        backdrop-filter: blur(10px) !important;
    }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 2px;
        background: rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        padding: 0.5rem;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: transparent !important;
        border-radius: 8px !important;
        color: #a0a0a0 !important;
        font-weight: 500 !important;
        border: none !important;
        padding: 0.75rem 1.5rem !important;
    }
    
    .stTabs [aria-selected="true"] {
        background: rgba(102, 126, 234, 0.3) !important;
        color: #ffffff !important;
    }
    
    /* Progress bar styling */
    .stProgress > div > div > div {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        border-radius: 6px !important;
    }
    
    /* Select box styling */
    .stSelectbox > div > div {
        background: rgba(255, 255, 255, 0.1) !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        border-radius: 8px !important;
        color: #ffffff !important;
    }
    
    /* Number input styling */
    .stNumberInput > div > div > input {
        background: rgba(255, 255, 255, 0.1) !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        border-radius: 8px !important;
        color: #ffffff !important;
    }
    
    /* Checkbox styling */
    .stCheckbox > label {
        color: #ffffff !important;
    }
    
    /* Code block styling */
    .stCode {
        background: rgba(0, 0, 0, 0.4) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 12px !important;
    }
    
    /* Info, success, error message styling */
    .stAlert {
        background: rgba(255, 255, 255, 0.05) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 12px !important;
        backdrop-filter: blur(10px) !important;
    }
    
    /* Expander styling */
    .streamlit-expander {
        background: rgba(255, 255, 255, 0.05) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 12px !important;
    }
    
    /* Dataframe styling */
    .stDataFrame {
        background: rgba(255, 255, 255, 0.05) !important;
        border-radius: 12px !important;
    }
    
    /* Text color overrides */
    h1, h2, h3, h4, h5, h6 {
        color: #ffffff !important;
        font-family: 'Inter', sans-serif !important;
    }
    
    p, span, div {
        color: #ffffff !important;
        font-family: 'Inter', sans-serif !important;
    }
    
    .stMarkdown {
        color: #ffffff !important;
    }
    
    /* Slider styling */
    .stSlider > div > div > div {
        background: rgba(102, 126, 234, 0.3) !important;
    }
    
    /* File uploader styling */
    .stFileUploader > div {
        background: rgba(255, 255, 255, 0.05) !important;
        border: 2px dashed rgba(255, 255, 255, 0.2) !important;
        border-radius: 12px !important;
    }
    
    /* Download button styling */
    .stDownloadButton > button {
        background: rgba(255, 255, 255, 0.1) !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        color: #ffffff !important;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'conversion_state' not in st.session_state:
    st.session_state.conversion_state = {
        'figma_data': None,
        'react_app_created': False,
        'pages_processed': 0,
        'total_pages': 0,
        'app_directory': None,
        'conversion_history': []
    }

def check_environment():
    """Check if required environment variables are set"""
    required_vars = ['FIGMA_TOKEN', 'AWS_ACCESS_KEY_ID', 'AWS_SECRET_ACCESS_KEY']
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    return missing_vars

def run_async(coro):
    """Helper to run async functions in Streamlit"""
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    return loop.run_until_complete(coro)

def main():
    # Hero Section
    st.markdown("""
    <div class="hero-section">
        <h1 class="hero-title">Turn your design into a live web app</h1>
        <p class="hero-subtitle">Generate, preview, and edit React code instantly.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Interactive Technology selector
    col1, col2 = st.columns([1, 1], gap="small")
    with col1:
        input_type = st.selectbox("", ["🎨 Figma", "🔗 Link"], label_visibility="collapsed")
    with col2:
        pass  # Empty column for spacing
    
    # Framework selection
    st.markdown("### Choose your tech stack:")
    framework_cols = st.columns(4)
    
    with framework_cols[0]:
        use_react = st.checkbox("⚛️ React", value=True)
    with framework_cols[1]:
        use_shadcn = st.checkbox("🌊 Shadcn", value=False)
    with framework_cols[2]:
        use_typescript = st.checkbox("📘 TypeScript", value=False)
    with framework_cols[3]:
        use_tailwind = st.checkbox("🎨 Tailwind CSS", value=False)
    
    # Sidebar for configuration
    with st.sidebar:
        st.markdown("## ⚙️ Configuration")
        
        # Environment check
        missing_vars = check_environment()
        if missing_vars:
            st.error(f"Missing environment variables: {', '.join(missing_vars)}")
            st.markdown("""
            **Required Environment Variables:**
            - `FIGMA_TOKEN`: Your Figma API token
            - `AWS_ACCESS_KEY_ID`: AWS access key for Bedrock
            - `AWS_SECRET_ACCESS_KEY`: AWS secret key for Bedrock
            - `AWS_REGION` (optional): AWS region (default: us-east-1)
            """)
            return
        else:
            st.success("✅ Environment configured correctly")
        
        # MCP Status
        if MCP_AVAILABLE:
            st.success("✅ MCP Server Available")
        else:
            st.error("❌ MCP Server Not Available")
            return
        
        st.markdown("---")
        
        # Advanced settings
        with st.expander("🔧 Advanced Settings"):
            depth_limit = st.number_input("Figma JSON Depth Limit", min_value=1, max_value=10, value=5)
            include_vectors = st.checkbox("Include Vector Paths", value=False)
            image_format = st.selectbox("Image Format", ["png", "jpg", "svg"], index=0)
            image_scale = st.slider("Image Scale", min_value=0.5, max_value=3.0, value=1.0, step=0.5)
    
    # Main content area
    # Show landing page if no active conversion
    if not st.session_state.conversion_state.get('figma_data'):
        # Main URL input section with dynamic placeholder based on selection
        placeholder_text = "🎨 Paste your Figma link here" if input_type == "🎨 Figma" else "🔗 Paste your link here"
        
        st.markdown('<div class="url-input-container">', unsafe_allow_html=True)
        
        col1, col2 = st.columns([4, 1])
        
        with col1:
            figma_url = st.text_input(
                "",
                placeholder=placeholder_text,
                help=f"Paste your {input_type.split(' ')[1]} URL here",
                label_visibility="collapsed"
            )
        
        with col2:
            import_button = st.button("→", type="primary", use_container_width=True, help=f"Import {input_type.split(' ')[1]} Design")
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Show selected technologies
        if any([use_react, use_shadcn, use_typescript, use_tailwind]):
            selected_techs = []
            if use_react: selected_techs.append("⚛️ React")
            if use_shadcn: selected_techs.append("🌊 Shadcn")
            if use_typescript: selected_techs.append("📘 TypeScript")
            if use_tailwind: selected_techs.append("🎨 Tailwind CSS")
            
            st.info(f"Selected technologies: {', '.join(selected_techs)}")
        
        # Process import if URL provided
        if figma_url and import_button:
            if input_type == "🎨 Figma":
                with st.spinner("🔄 Importing Figma design..."):
                    result = run_async(figma_to_json(
                        figma_url=figma_url,
                        depth=depth_limit if depth_limit else None,
                        include_vector_paths=include_vectors,
                        output_file="figma_data.json"
                    ))
                    
                    if result.get('success'):
                        st.session_state.conversion_state['figma_data'] = result
                        st.session_state.conversion_state['selected_techs'] = {
                            'react': use_react,
                            'shadcn': use_shadcn,
                            'typescript': use_typescript,
                            'tailwind': use_tailwind
                        }
                        st.rerun()  # Refresh to show tabs
                    else:
                        st.markdown(f'<div class="error-card">❌ Import failed: {result.get("error", "Unknown error")}</div>', unsafe_allow_html=True)
            else:
                st.warning("🔗 Link import not yet implemented. Please use Figma URLs for now.")
        
        return  # Don't show tabs until Figma is imported
    
    # Show tabs once Figma data is available
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["🚀 Convert", "📊 Dashboard", "🎨 Preview", "📁 Files", "📖 Help"])
    
    with tab1:
        st.markdown("## 🚀 Convert Figma to React")
        
        # Show current status
        if st.session_state.conversion_state.get('figma_data'):
            st.success("✅ Figma design loaded")
        
        # URL Input
        col1, col2 = st.columns([4, 1])
        
        with col1:
            figma_url = st.text_input(
                "Figma URL",
                placeholder="https://www.figma.com/file/...",
                help="Paste your Figma design URL here"
            )
        
        with col2:
            st.markdown("<br>", unsafe_allow_html=True)  # Spacing
            import_button = st.button("Import", type="primary", use_container_width=True)
        
        # App Settings
        with st.expander("⚙️ App Settings"):
            app_name = st.text_input("React App Name", value="my-figma-app")
            col1, col2 = st.columns(2)
            with col1:
                use_typescript = st.checkbox("TypeScript", value=False)
                use_tailwind = st.checkbox("Tailwind CSS", value=True)
            with col2:
                use_shadcn = st.checkbox("Shadcn UI", value=False)
                responsive_design = st.checkbox("Responsive Design", value=True)
        
        # Conversion Process
        if figma_url and import_button:
            settings = {
                'typescript': use_typescript,
                'tailwind': use_tailwind,
                'shadcn': use_shadcn,
                'responsive': responsive_design
            }
            
            success = convert_figma_to_react(figma_url, app_name, settings)
            
            if success:
                st.session_state.conversion_state['figma_data'] = True
                st.session_state.conversion_state['react_app_created'] = True
                
                # Add to conversion history
                if 'conversion_history' not in st.session_state.conversion_state:
                    st.session_state.conversion_state['conversion_history'] = []
                
                st.session_state.conversion_state['conversion_history'].append({
                    'app_name': app_name,
                    'timestamp': time.strftime("%Y-%m-%d %H:%M:%S"),
                    'pages': st.session_state.conversion_state.get('total_pages', 0),
                    'status': 'Completed'
                })
    
    with tab2:
        st.markdown("## 📊 Conversion Dashboard")
        
        # Metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown("""
            <div class="metric-card">
                <h3>📁 Projects</h3>
                <h2>{}</h2>
            </div>
            """.format(len(st.session_state.conversion_state.get('conversion_history', []))), unsafe_allow_html=True)
        
        with col2:
            st.markdown("""
            <div class="metric-card">
                <h3>📄 Pages</h3>
                <h2>{}</h2>
            </div>
            """.format(st.session_state.conversion_state.get('total_pages', 0)), unsafe_allow_html=True)
        
        with col3:
            st.markdown("""
            <div class="metric-card">
                <h3>✅ Processed</h3>
                <h2>{}</h2>
            </div>
            """.format(st.session_state.conversion_state.get('pages_processed', 0)), unsafe_allow_html=True)
        
        with col4:
            st.markdown("""
            <div class="metric-card">
                <h3>⚛️ Components</h3>
                <h2>{}</h2>
            </div>
            """.format(st.session_state.conversion_state.get('pages_processed', 0)), unsafe_allow_html=True)
        
        # Progress visualization
        if st.session_state.conversion_state.get('total_pages', 0) > 0:
            st.markdown("### 📈 Conversion Progress")
            progress = st.session_state.conversion_state.get('pages_processed', 0) / st.session_state.conversion_state.get('total_pages', 1)
            st.progress(progress)
            st.write(f"Progress: {st.session_state.conversion_state.get('pages_processed', 0)}/{st.session_state.conversion_state.get('total_pages', 0)} pages")
        
        # Conversion history
        st.markdown("### 📋 Recent Conversions")
        if st.session_state.conversion_state.get('conversion_history'):
            df = pd.DataFrame(st.session_state.conversion_state['conversion_history'])
            st.dataframe(df, use_container_width=True)
        else:
            st.info("No conversions yet. Start by importing a Figma design!")
    
    with tab3:
        st.markdown("## 🎨 Preview Generated Components")
        
        if st.session_state.conversion_state.get('app_directory'):
            app_dir = Path(st.session_state.conversion_state['app_directory'])
            pages_dir = app_dir / "src" / "pages"
            
            if pages_dir.exists():
                page_files = list(pages_dir.glob("*.jsx"))
                
                if page_files:
                    selected_file = st.selectbox("Select Component to Preview", page_files)
                    
                    if selected_file:
                        with open(selected_file, 'r', encoding='utf-8') as f:
                            content = f.read()
                        
                        st.markdown(f"### 📄 {selected_file.name}")
                        st.code(content, language='javascript')
                        
                        # Option to download the file
                        st.download_button(
                            label="📥 Download Component",
                            data=content,
                            file_name=selected_file.name,
                            mime="text/javascript"
                        )
                else:
                    st.info("No components generated yet. Start the conversion process!")
            else:
                st.info("No React app created yet. Complete the conversion steps first!")
        else:
            st.info("No React app directory found. Create a React app first!")
    
    with tab4:
        st.markdown("## 📁 File Management")
        
        if st.session_state.conversion_state.get('app_directory'):
            app_dir = Path(st.session_state.conversion_state['app_directory'])
            
            st.markdown(f"### 📂 Project Directory: `{app_dir.name}`")
            
            # Display project structure
            if app_dir.exists():
                st.markdown("#### 🌳 Project Structure")
                display_directory_tree(app_dir, st, max_depth=3)
                
                # Download entire project
                if st.button("📦 Download Complete Project", type="primary"):
                    with st.spinner("Creating project archive..."):
                        zip_path = create_project_zip(app_dir)
                        if zip_path:
                            with open(zip_path, 'rb') as f:
                                st.download_button(
                                    label="📥 Download Project ZIP",
                                    data=f.read(),
                                    file_name=f"{app_dir.name}.zip",
                                    mime="application/zip"
                                )
                
                # Package.json preview
                package_json = app_dir / "package.json"
                if package_json.exists():
                    st.markdown("#### 📋 Package.json")
                    with open(package_json, 'r') as f:
                        package_data = json.load(f)
                    st.json(package_data)
        else:
            st.info("No active project. Create a React app first!")
    
    with tab5:
        st.markdown("## 📖 Help & Documentation")
        
        st.markdown("""
        ### 🚀 Getting Started
        
        1. **Setup Environment Variables**
           - `FIGMA_TOKEN`: Get from Figma Account Settings → Personal Access Tokens
           - `AWS_ACCESS_KEY_ID` & `AWS_SECRET_ACCESS_KEY`: AWS credentials for Bedrock
        
        2. **Import Figma Design**
           - Paste your Figma design URL
           - Click "Import Figma Design"
        
        3. **Create React App**
           - Choose app name and settings
           - Click "Create React App"
        
        4. **Generate Components**
           - Process all pages or individual pages
           - Components are generated in `src/pages/`
        
        ### 🛠️ Features
        
        - **Automated Conversion**: Convert Figma designs to React components
        - **Image Handling**: Automatic image extraction and optimization
        - **Component Organization**: Clean project structure
        - **Batch Processing**: Process multiple pages at once
        - **Preview & Download**: Review generated code and download projects
        
        ### 🔧 Advanced Options
        
        - **Depth Limit**: Control how deep to parse Figma hierarchy
        - **Vector Paths**: Include SVG path data for vector shapes
        - **Image Formats**: Choose PNG, JPG, or SVG for assets
        - **Image Scaling**: Adjust image resolution
        
        ### 🤝 Support
        
        - Check environment variables are set correctly
        - Ensure Figma file is accessible (public or you have access)
        - Verify AWS Bedrock permissions for AI code generation
        
        ### 🛠️ Available MCP Tools
        """)
        
        # Display available MCP tools
        if MCP_AVAILABLE:
            tools_info = [
                {"Tool": "download_figma_design", "Description": "Download Figma file to JSON"},
                {"Tool": "create_react_app", "Description": "Create React app structure"},
                {"Tool": "get_figma_page_details", "Description": "Get details of specific page"},
                {"Tool": "get_figma_frame_details", "Description": "Get frame details for components"},
                {"Tool": "get_frames_order", "Description": "Get frame navigation order"},
                {"Tool": "download_figma_images", "Description": "Download image assets"},
                {"Tool": "write_to_file", "Description": "Write generated React code"},
                {"Tool": "read_from_file", "Description": "Read existing files"},
                {"Tool": "get_project_structure", "Description": "View project file structure"},
                {"Tool": "store_progress", "Description": "Save conversion progress"},
                {"Tool": "read_progress", "Description": "Load conversion progress"},
                {"Tool": "get_figma_frame_embedding", "Description": "AI analysis of UI patterns"},
                {"Tool": "compare_frame_embeddings", "Description": "Compare UI similarities"},
                {"Tool": "compare_existing_code", "Description": "Avoid code duplication"}
            ]
            
            df = pd.DataFrame(tools_info)
            st.dataframe(df, use_container_width=True)

def generate_placeholder_component(page_num: int, page_data: Dict[str, Any]) -> str:
    """Generate a placeholder React component for a page"""
    page_name = page_data.get('name', f'Page{page_num}')
    
    return f'''import React from 'react';

const Page{page_num} = () => {{
  return (
    <div className="page-{page_num}" style={{{{
      width: '100%',
      minHeight: '100vh',
      backgroundColor: '#f5f5f5',
      padding: '20px',
      boxSizing: 'border-box'
    }}}}>
      <h1>Figma Page: {page_name}</h1>
      <div style={{{{
        backgroundColor: 'white',
        padding: '20px',
        borderRadius: '8px',
        boxShadow: '0 2px 10px rgba(0,0,0,0.1)',
        margin: '20px 0'
      }}}}>
        <h2>Generated from Figma Design</h2>
        <p>This component was automatically generated from your Figma design.</p>
        <p>Page Number: {page_num}</p>
        <p>Original Name: {page_name}</p>
      </div>
    </div>
  );
}};

export default Page{page_num};
'''

def display_directory_tree(directory: Path, st_obj, prefix: str = "", max_depth: int = 3, current_depth: int = 0):
    """Display directory structure in Streamlit"""
    if current_depth >= max_depth:
        return
    
    items = sorted(directory.iterdir(), key=lambda x: (x.is_file(), x.name))
    
    for i, item in enumerate(items):
        is_last = i == len(items) - 1
        current_prefix = "└── " if is_last else "├── "
        
        if item.is_dir():
            st_obj.text(f"{prefix}{current_prefix}📁 {item.name}/")
            if current_depth < max_depth - 1:
                next_prefix = prefix + ("    " if is_last else "│   ")
                display_directory_tree(item, st_obj, next_prefix, max_depth, current_depth + 1)
        else:
            icon = get_file_icon(item.suffix)
            st_obj.text(f"{prefix}{current_prefix}{icon} {item.name}")

def get_file_icon(suffix: str) -> str:
    """Get icon for file type"""
    icons = {
        '.js': '📄', '.jsx': '⚛️', '.ts': '📘', '.tsx': '⚛️',
        '.json': '📋', '.md': '📝', '.css': '🎨', '.html': '🌐',
        '.png': '🖼️', '.jpg': '🖼️', '.jpeg': '🖼️', '.svg': '🎨',
        '.zip': '📦', '.git': '📂'
    }
    return icons.get(suffix.lower(), '📄')

def create_project_zip(project_dir: Path) -> str:
    """Create a ZIP file of the project directory"""
    try:
        zip_path = f"{project_dir.name}.zip"
        
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for file_path in project_dir.rglob('*'):
                if file_path.is_file() and not file_path.name.startswith('.'):
                    arcname = file_path.relative_to(project_dir.parent)
                    zipf.write(file_path, arcname)
        
        return zip_path
    except Exception as e:
        st.error(f"Failed to create ZIP: {e}")
        return None

if __name__ == "__main__":
    main()