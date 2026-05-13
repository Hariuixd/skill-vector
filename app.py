import streamlit as st
import pandas as pd
import os
import plotly.graph_objects as go
import graphviz
from analyzer import SkillsAnalyzer

# Page config
st.set_page_config(page_title="AI Skills Gap Analyzer", page_icon="🎓", layout="wide")

# Custom CSS for styling
st.markdown("""
<style>
    .header-box {
        background-color: #0047AB;
        color: white;
        padding: 15px;
        border-radius: 10px;
        text-align: center;
        margin-bottom: 20px;
    }
    .section-header {
        background-color: #f0f2f6;
        padding: 10px;
        border-radius: 5px;
        font-weight: bold;
        margin-bottom: 10px;
        color: #333;
    }
    .skill-missing {
        background-color: #ffebee;
        color: #c62828;
        padding: 5px 10px;
        border-radius: 15px;
        margin-bottom: 5px;
        display: block;
    }
    .skill-met {
        background-color: #e8f5e9;
        color: #2e7d32;
        padding: 5px 10px;
        border-radius: 15px;
        margin-bottom: 5px;
        display: block;
    }
    .role-header {
        background-color: #d32f2f;
        color: white;
        padding: 10px;
        border-radius: 5px;
        text-align: center;
        font-weight: bold;
        margin-bottom: 15px;
    }
    .card {
        background-color: white;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        margin-bottom: 15px;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="header-box"><h1>AI-Powered Skills Gap Analyzer for Engineering Careers 🎓📊🤖</h1></div>', unsafe_allow_html=True)

# Sidebar for configuration
with st.sidebar:
    st.header("Configuration")
    # api_key = st.text_input("OpenAI API Key", type="password", help="Enter your OpenAI API key for AI-powered analysis. If empty, mock data will be used.")
    api_key = None # Default to mock mode
    
    st.info("Upload your own data or use the default samples.")
    
    # Data Loading
    st.subheader("1. Student Profile")
    student_file = st.file_uploader("Upload Student Profile (CSV)", type=["csv"])
    if student_file:
        students_df = pd.read_csv(student_file)
    else:
        try:
            students_df = pd.read_csv("data/student_profiles.csv")
        except:
            students_df = pd.DataFrame()

    student_data = {}
    if not students_df.empty:
        selected_student_name = st.selectbox("Select Student", students_df["Name"].unique() if "Name" in students_df.columns else [])
        if selected_student_name:
            student_data = students_df[students_df["Name"] == selected_student_name].iloc[0].to_dict()

    st.subheader("2. Job Requirements")
    job_file = st.file_uploader("Upload Job Requirements (CSV)", type=["csv"])
    if job_file:
        jobs_df = pd.read_csv(job_file)
    else:
        try:
            jobs_df = pd.read_csv("data/job_roles.csv")
        except:
            jobs_df = pd.DataFrame()

    job_data = {}
    if not jobs_df.empty:
        selected_role = st.selectbox("Select Job Role", jobs_df["Role"].unique() if "Role" in jobs_df.columns else [])
        if selected_role:
            job_data = jobs_df[jobs_df["Role"] == selected_role].iloc[0].to_dict()

    st.divider()
    analyze_btn = st.button("🚀 Analyze Skills Gap", type="primary")

# Main Content
if analyze_btn:
    if not student_data or not job_data:
        st.error("Please ensure both Student and Job data are selected.")
    else:
        with st.spinner("Analyzing profile against job requirements..."):
            analyzer = SkillsAnalyzer(api_key=api_key)
            result = analyzer.analyze_gap(student_data, job_data)
            
            # --- Top Section ---
            col1, col2, col3 = st.columns([1, 1, 1])

            # Left Column: Student Profile
            with col1:
                st.markdown('<div class="section-header" style="background-color: #1976d2; color: white;">Student Profile</div>', unsafe_allow_html=True)
                with st.container(border=True):
                    st.markdown(f"**Name:** {student_data.get('Name', 'N/A')}")
                    st.markdown(f"**CGPA:** {student_data.get('CGPA', 'N/A')}")
                    
                    st.markdown("**Coursework:**")
                    st.caption(student_data.get('Coursework', 'N/A'))
                    
                    st.markdown("**Certifications:**")
                    st.caption(student_data.get('Certifications', 'N/A'))
                    
                    st.markdown("**Internships:**")
                    st.caption(student_data.get('Internships', 'N/A'))

            # Center Column: Gauge Chart
            with col2:
                st.markdown('<div class="section-header" style="text-align: center;">Career Readiness Score</div>', unsafe_allow_html=True)
                score = result.get('readiness_score', 0)
                
                fig = go.Figure(go.Indicator(
                    mode = "gauge+number",
                    value = score,
                    domain = {'x': [0, 1], 'y': [0, 1]},
                    title = {'text': "Readiness %"},
                    gauge = {
                        'axis': {'range': [None, 100], 'tickwidth': 1, 'tickcolor': "darkblue"},
                        'bar': {'color': "darkblue"},
                        'bgcolor': "white",
                        'borderwidth': 2,
                        'bordercolor': "gray",
                        'steps': [
                            {'range': [0, 50], 'color': '#ffcdd2'},
                            {'range': [50, 80], 'color': '#fff9c4'},
                            {'range': [80, 100], 'color': '#c8e6c9'}],
                        'threshold': {
                            'line': {'color': "red", 'width': 4},
                            'thickness': 0.75,
                            'value': score}}))
                
                fig.update_layout(height=300, margin=dict(l=20, r=20, t=50, b=20))
                st.plotly_chart(fig, use_container_width=True)
                
                status_text = "High Readiness" if score >= 80 else "Moderate Readiness" if score >= 50 else "Needs Improvement"
                st.markdown(f"<div style='text-align: center; font-weight: bold;'>{status_text}</div>", unsafe_allow_html=True)

            # Right Column: Skill Gap Analysis
            with col3:
                st.markdown('<div class="section-header">Skill Gap Analysis</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="role-header">Target Role: {job_data.get("Role", "Engineer")}</div>', unsafe_allow_html=True)
                
                with st.container(border=True):
                    st.markdown("**Missing Competencies:**")
                    missing = result.get("missing_competencies", [])
                    if missing:
                        for skill in missing:
                            st.markdown(f'<span class="skill-missing">🔴 {skill}</span>', unsafe_allow_html=True)
                    else:
                        st.success("No missing skills!")
                    
                    st.markdown("---")
                    
                    st.markdown("**Required Skills Met:**")
                    matched = result.get("matched_skills", [])
                    if matched:
                        for skill in matched:
                            st.markdown(f'<span class="skill-met">🟢 {skill}</span>', unsafe_allow_html=True)
                    else:
                        st.info("No direct skill matches found.")
            # --- Middle Section: Personalized Learning Path (Flowchart) ---
            st.markdown('<div class="header-box" style="background-color: #0047AB; margin-top: 20px;">Personalized Learning Path</div>', unsafe_allow_html=True)
            
            path_data = result.get("recommended_learning_path", [])
            
            if path_data:
                try:
                    # Create Graphviz flowchart
                    graph = graphviz.Digraph()
                    graph.attr(rankdir='LR')
                    graph.attr('node', shape='box', style='filled', fontname='Helvetica')
                    
                    # Add nodes
                    courses = [item for item in path_data if item.get('type') == 'Course']
                    projects = [item for item in path_data if item.get('type') == 'Project']
                    certs = [item for item in path_data if item.get('type') == 'Certification']

                    with st.expander("View Detailed List", expanded=False):
                         lp_col1, lp_col2, lp_col3 = st.columns(3)
                         with lp_col1:
                             st.markdown("### 📚 Courses")
                             for c in courses: st.info(f"**{c['topic']}**")
                         with lp_col2:
                             st.markdown("### 🛠️ Projects")
                             for p in projects: st.info(f"**{p['topic']}**")
                         with lp_col3:
                             st.markdown("### 📜 Certifications")
                             for c in certs: st.info(f"**{c['topic']}**")

                    # Build Graph
                    graph.node('Start', 'Start Learning Path', shape='oval', fillcolor='#e1f5fe')
                    
                    prev_node = 'Start'
                    
                    # Add Courses Layer
                    for i, item in enumerate(courses):
                        node_id = f"Course_{i}"
                        graph.node(node_id, f"Course:\n{item['topic']}", fillcolor='#ffcc80')
                        graph.edge(prev_node, node_id)
                        prev_node = node_id # Sequential

                    # Add Projects Layer (Parallel if multiple)
                    project_start_node = prev_node
                    for i, item in enumerate(projects):
                        node_id = f"Project_{i}"
                        graph.node(node_id, f"Project:\n{item['topic']}", fillcolor='#90caf9')
                        graph.edge(project_start_node, node_id)
                        prev_node = node_id # Linear for simplicity, or could be parallel
                    
                    # Add Certs Layer
                    for i, item in enumerate(certs):
                        node_id = f"Cert_{i}"
                        graph.node(node_id, f"Certification:\n{item['topic']}", fillcolor='#b39ddb')
                        graph.edge(prev_node, node_id)
                        prev_node = node_id

                    graph.node('End', 'Career Ready! 🚀', shape='oval', fillcolor='#c8e6c9')
                    graph.edge(prev_node, 'End')

                    st.graphviz_chart(graph, use_container_width=True)
                    
                except Exception as e:
                    # Fallback if Graphviz binary is not installed
                    st.warning("Graphviz is not installed or configured correctly. Showing list view instead.")
                    st.error(f"Error: {e}")
                    
                    lp_col1, lp_col2, lp_col3 = st.columns(3)
                    
                    courses = [item for item in path_data if item.get('type') == 'Course']
                    projects = [item for item in path_data if item.get('type') == 'Project']
                    certs = [item for item in path_data if item.get('type') == 'Certification']
                    
                    with lp_col1:
                        st.markdown('<div class="section-header" style="background-color: #ffcc80;">Recommended Courses</div>', unsafe_allow_html=True)
                        for item in courses:
                            st.info(f"**{item.get('topic')}**\n\n{item.get('description')}")

                    with lp_col2:
                        st.markdown('<div class="section-header" style="background-color: #90caf9;">Suggested Projects</div>', unsafe_allow_html=True)
                        for item in projects:
                            st.info(f"**{item.get('topic')}**\n\n{item.get('description')}")
                    
                    with lp_col3:
                        st.markdown('<div class="section-header" style="background-color: #9fa8da;">Recommended Certifications & Tools</div>', unsafe_allow_html=True)
                        for item in certs:
                            st.info(f"**{item.get('topic')}**\n\n{item.get('description')}")
            else:
                st.info("No learning path generated.")

            # --- Bottom Section: Action Plan ---
            st.markdown('<div class="header-box" style="background-color: #0047AB; margin-top: 20px;">Action Plan</div>', unsafe_allow_html=True)
            
            action_plan = result.get("action_plan", [])
            if action_plan:
                cols = st.columns(len(action_plan))
                for i, step in enumerate(action_plan):
                    with cols[i]:
                        st.markdown(f"""
                        <div style="text-align: center; padding: 10px; border: 1px solid #ddd; border-radius: 10px;">
                            <h2 style="color: #0047AB;">{i+1}</h2>
                            <p>{step}</p>
                        </div>
                        """, unsafe_allow_html=True)
else:
    st.info("👈 Please configure the analysis in the sidebar and click 'Analyze Skills Gap' to begin.")

