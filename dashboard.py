import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Page configuration
st.set_page_config(
    page_title="E-Waste Regulatory Assistant",
    page_icon="♻️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #2E7D32;
        text-align: center;
        margin-bottom: 1rem;
    }
    .hazard-critical {
        background-color: #ff4444;
        color: white;
        padding: 10px;
        border-radius: 5px;
        font-weight: bold;
    }
    .hazard-high {
        background-color: #ff8800;
        color: white;
        padding: 10px;
        border-radius: 5px;
        font-weight: bold;
    }
    .hazard-moderate {
        background-color: #ffcc00;
        color: black;
        padding: 10px;
        border-radius: 5px;
        font-weight: bold;
    }
    .hazard-low {
        background-color: #00cc44;
        color: white;
        padding: 10px;
        border-radius: 5px;
        font-weight: bold;
    }
    .success-box {
        background-color: #d4edda;
        color: #155724;
        padding: 15px;
        border-radius: 5px;
        border-left: 5px solid #28a745;
    }
    .warning-box {
        background-color: #fff3cd;
        color: #856404;
        padding: 15px;
        border-radius: 5px;
        border-left: 5px solid #ffc107;
    }
    .danger-box {
        background-color: #f8d7da;
        color: #721c24;
        padding: 15px;
        border-radius: 5px;
        border-left: 5px solid #dc3545;
    }
</style>
""", unsafe_allow_html=True)

# API URL (change if backend runs on different port)
API_URL = "http://localhost:8000"

# Title
st.markdown('<h1 class="main-header">♻️ E-Waste Regulatory & Classification Assistant</h1>', unsafe_allow_html=True)
st.markdown("---")

# Check backend connection
try:
    response = requests.get(f"{API_URL}/health", timeout=2)
    backend_connected = response.status_code == 200
except:
    backend_connected = False

if not backend_connected:
    st.error("❌ Backend not connected. Please start the backend server with: `uvicorn app.main:app --reload` in the backend folder")
    st.stop()

# Sidebar
with st.sidebar:
    st.header("📊 Dataset Statistics")
    
    try:
        stats = requests.get(f"{API_URL}/stats").json()
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Total Devices", stats.get('total_devices', 0))
        with col2:
            recycling_rate = stats.get('recycling_rate', 0)
            st.metric("Recycling Rate", f"{recycling_rate:.1f}%")
        
        st.metric("Avg Carbon Footprint", f"{stats.get('avg_carbon', 0):.1f} kg")
        
        # Hazard distribution chart
        st.subheader("Hazard Distribution")
        hazard_data = stats.get('hazard_distribution', {})
        if hazard_data:
            fig = px.pie(
                values=list(hazard_data.values()),
                names=list(hazard_data.keys()),
                title="Hazard Levels",
                color_discrete_sequence=px.colors.qualitative.Set3
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Top brands
        st.subheader("Top Brands")
        brands = stats.get('brands', {})
        if brands:
            brand_df = pd.DataFrame(list(brands.items()), columns=['Brand', 'Count']).head(5)
            fig = px.bar(brand_df, x='Brand', y='Count', title="Most Common Brands")
            st.plotly_chart(fig, use_container_width=True)
            
    except Exception as e:
        st.warning(f"Could not fetch stats: {e}")
    
    st.markdown("---")
    st.header("💡 Quick Tips")
    st.info("""
    ✅ Remove batteries before disposal  
    ✅ Wipe all personal data  
    ✅ Use authorized recyclers  
    ✅ Check manufacturer take-back programs  
    ❌ Never dispose in regular trash  
    """)

# Main content
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("🔍 E-Waste Query Analysis")
    
    # Example queries
    with st.expander("📝 Example Queries (Click to try)"):
        example_queries = [
            "How do I dispose of an old Dell laptop with a swollen battery?",
            "What are the hazards of lithium batteries?",
            "Where can I recycle HP printer cartridges?",
            "Is it safe to throw away old mobile phones?",
            "What regulations apply to e-waste recycling in India?"
        ]
        for eq in example_queries:
            if st.button(eq, key=eq):
                st.session_state['query'] = eq
                st.rerun()
    
    # Query input
    query = st.text_area(
        "Describe your e-waste device or question:",
        value=st.session_state.get('query', ''),
        placeholder="Example: How to dispose of an old laptop with lithium battery?",
        height=100
    )
    
    if st.button("🔍 Analyze", type="primary", use_container_width=True):
        if query:
            with st.spinner("🔍 Analyzing your query..."):
                try:
                    response = requests.post(
                        f"{API_URL}/analyze",
                        json={"query": query},
                        timeout=30
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        st.session_state['result'] = result
                        st.success("✅ Analysis complete!")
                    else:
                        st.error(f"Error: {response.status_code} - {response.text}")
                except Exception as e:
                    st.error(f"Connection error: {e}")
        else:
            st.warning("⚠️ Please enter a query")
    
    # Display results
    if 'result' in st.session_state:
        result = st.session_state['result']
        
        # Hazard level color
        hazard = result['hazard_level'].upper()
        if hazard == "CRITICAL":
            hazard_class = "hazard-critical"
        elif hazard == "HIGH":
            hazard_class = "hazard-high"
        elif hazard == "MODERATE":
            hazard_class = "hazard-moderate"
        else:
            hazard_class = "hazard-low"
        
        # Results in tabs
        tab1, tab2, tab3 = st.tabs(["📱 Device & Hazards", "♻️ Disposal", "📜 Regulations"])
        
        with tab1:
            st.markdown(f"**Device Type:** {result['device_type']}")
            st.markdown(f"**Confidence:** {result['confidence_score']*100:.1f}%")
            st.markdown(f"**Hazard Level:** <span class='{hazard_class}'>{hazard}</span>", unsafe_allow_html=True)
            
            st.markdown("**Hazardous Materials:**")
            for material in result['hazard_materials']:
                st.markdown(f"- ⚠️ {material.strip()}")
        
        with tab2:
            st.markdown("**Disposal Method:**")
            st.markdown(f'<div class="warning-box">{result["disposal_method"]}</div>', unsafe_allow_html=True)
            
            st.markdown("**Recycling Recommendation:**")
            st.markdown(f'<div class="success-box">{result["recycling_recommendation"]}</div>', unsafe_allow_html=True)
        
        with tab3:
            st.markdown("**Relevant Regulations:**")
            for i, reg in enumerate(result['regulations'][:5], 1):
                with st.expander(f"📜 Regulation {i}"):
                    st.write(reg)

with col2:
    st.subheader("⚠️ Safety First!")
    
    # Safety tips based on hazard level
    if 'result' in st.session_state:
        hazard = st.session_state['result']['hazard_level'].upper()
        if hazard in ["CRITICAL", "HIGH"]:
            st.markdown("""
            <div class="danger-box">
            <strong>⚠️ URGENT SAFETY PRECAUTIONS:</strong><br>
            • Do NOT attempt to disassemble<br>
            • Keep away from heat sources<br>
            • Store in cool, dry place<br>
            • Contact professional recycler immediately
            </div>
            """, unsafe_allow_html=True)
    
    st.subheader("📱 Common Device Hazards")
    st.markdown("""
    | Device | Hazard Level | Key Materials |
    |--------|--------------|---------------|
    | Mobile Phone | High | Lithium, Lead |
    | Laptop | High | Lithium, Lead |
    | Battery | Critical | Lithium, Cobalt |
    | Printer | Moderate | Toner, Plastic |
    | TV/Monitor | High | Lead, Mercury |
    """)
    
    st.subheader("🏢 Authorized Recyclers")
    st.info("""
    Find authorized e-waste recyclers:
    - CPCB website: cpcb.nic.in
    - Local municipal corporation
    - Manufacturer take-back programs
    """)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: gray;'>
    <p>Powered by RAG (Retrieval-Augmented Generation) | Data from E-Waste (Management) Rules 2022</p>
    <p>⚠️ This is for informational purposes. Always consult authorized recyclers for proper disposal.</p>
</div>
""", unsafe_allow_html=True)