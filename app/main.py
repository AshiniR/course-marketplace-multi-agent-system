import streamlit as st
import json
import asyncio
from datetime import datetime
import sys
import os
import time

# Add the app directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agents.CoordinatorAgent import CoordinatorAgent
from agents.CourseraAgent import CourseraAgent
from agents.UdemyAgent import UdemyAgent
from agents.UdacityAgent import UdacityAgent
from agents.OnlineTeacherAgent import OnlineTeacherAgent
from config import get_llm_response, AGENT_METADATA


# SPADE agent credentials - using localhost XMPP server
COORDINATOR_JID = "coordinator@localhost"
COORDINATOR_PASSWORD = "1234"

COURSERA_JID = "coursera@localhost"
COURSERA_PASSWORD = "1234"

UDEMY_JID = "udemy@localhost"
UDEMY_PASSWORD = "1234"

UDACITY_JID = "udacity@localhost"
UDACITY_PASSWORD = "1234"

TEACHER_JID = "teacher@localhost"
TEACHER_PASSWORD = "1234"

# Global agents storage
_agents_started = False
_coordinator = None
_resource_agents = []


def load_json_data(filepath):
    """Load data from JSON file"""
    # Get the directory where main.py is located
    base_dir = os.path.dirname(os.path.abspath(__file__))
    full_path = os.path.join(base_dir, filepath)
    with open(full_path, 'r') as f:
        return json.load(f)


async def start_agents():
    """Start all SPADE agents"""
    global _agents_started, _coordinator, _resource_agents
    
    if _agents_started:
        print("[DEBUG] Agents already started")
        return
    
    print("[DEBUG] Starting SPADE agents...")
    
    try:
        # Start resource agents
        coursera = CourseraAgent(COURSERA_JID, COURSERA_PASSWORD)
        await coursera.start()
        print(f"[DEBUG] ✅ Coursera Agent started: {COURSERA_JID}")
        
        udemy = UdemyAgent(UDEMY_JID, UDEMY_PASSWORD)
        await udemy.start()
        print(f"[DEBUG] ✅ Udemy Agent started: {UDEMY_JID}")
        
        udacity = UdacityAgent(UDACITY_JID, UDACITY_PASSWORD)
        await udacity.start()
        print(f"[DEBUG] ✅ Udacity Agent started: {UDACITY_JID}")
        
        teacher = OnlineTeacherAgent(TEACHER_JID, TEACHER_PASSWORD)
        await teacher.start()
        print(f"[DEBUG] ✅ Online Teacher Agent started: {TEACHER_JID}")
        
        _resource_agents = [coursera, udemy, udacity, teacher]
        
        # Start coordinator agent
        resource_jids = [COURSERA_JID, UDEMY_JID, UDACITY_JID, TEACHER_JID]
        coordinator = CoordinatorAgent(COORDINATOR_JID, COORDINATOR_PASSWORD, resource_jids)
        await coordinator.start()
        print(f"[DEBUG] ✅ Coordinator Agent started: {COORDINATOR_JID}")
        
        _coordinator = coordinator
        _agents_started = True
        
        # Give agents time to initialize
        await asyncio.sleep(2)
        print("[DEBUG] All agents initialized successfully")
        
    except Exception as e:
        print(f"[DEBUG] ❌ Error starting agents: {e}")
        raise


async def query_agents(user_request):
    """Query agents using SPADE communication"""
    global _coordinator
    
    print(f"[DEBUG] User request received: {user_request}")
    
    if not _agents_started or _coordinator is None:
        print("[DEBUG] Starting agents for the first time...")
        await start_agents()
    
    print("[DEBUG] Coordinator broadcasting request to resource agents...")
    
    # Send request through coordinator
    responses = await _coordinator.coordinate_request(user_request)
    
    print(f"[DEBUG] Received {len(responses)} responses from resource agents")
    
    return responses


def match_courses_logic(user_request):
    """
    Use SPADE agents to match courses
    """
    print("[DEBUG] Starting SPADE agent communication...")
    
    try:
        # Run async query
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        results = loop.run_until_complete(query_agents(user_request))
        
        print(f"[DEBUG] Final results: {len(results)} providers responded")
        return results
        
    except Exception as e:
        print(f"[DEBUG] ❌ Error in SPADE communication: {e}")
        print("[DEBUG] Falling back to direct JSON matching...")
        
        # Fallback to direct matching if SPADE fails
        results = []
        resources = [
            ('data/resource/coursera.json', 'Coursera'),
            ('data/resource/udemy.json', 'Udemy'),
            ('data/resource/udacity.json', 'Udacity'),
            ('data/resource/online_teacher.json', 'Online Teacher')
        ]
        
        for filepath, provider in resources:
            data = load_json_data(filepath)
            matching_courses = []
            
            for course in data['courses']:
                match = True
                
                if user_request.get('field') and user_request['field']:
                    if user_request['field'].lower() != course['field'].lower():
                        match = False
                
                if user_request.get('sub_field') and user_request['sub_field']:
                    if user_request['sub_field'].lower() != course['sub_field'].lower():
                        match = False
                
                if user_request.get('level') and user_request['level']:
                    if user_request['level'].lower() != course['level'].lower():
                        match = False
                
                if user_request.get('course_type') and user_request['course_type']:
                    if user_request['course_type'].lower() != course['course_type'].lower():
                        match = False
                
                if user_request.get('duration') and user_request['duration']:
                    if user_request['duration'] != course['duration']:
                        match = False
                
                if user_request.get('budget') and user_request['budget']:
                    if user_request['budget'] != course['budget']:
                        match = False
                
                if match:
                    matching_courses.append(course)
            
            if matching_courses:
                results.append({
                    'provider': provider,
                    'courses': matching_courses
                })
        
        return results


def display_agent_responses(results):
    """Display agent responses in conversational format"""
    if not results:
        st.warning("❌ **Coordinator Agent:** No resource agents found matching courses for your criteria.")
        return
    
    # Display coordinator message
    st.info(f"📨 **Coordinator Agent:** Received {len(results)} response(s) from resource agents")
    
    # Display each agent's response in compact format
    for result in results:
        provider = result['provider']
        courses = result['courses']
        
        if courses:
            # Agent found courses - compact display with negotiate button
            col_left, col_right = st.columns([3, 1])
            with col_left:
                st.success(f"✅ **{provider} Agent:** {len(courses)} course(s) found")
            with col_right:
                if st.button(f"💬 Negotiate", key=f"negotiate_{provider}", use_container_width=True):
                    st.session_state[f"show_dialog_{provider}"] = True
            
            # Show dialog if button was clicked
            if st.session_state.get(f"show_dialog_{provider}", False):
                negotiate_dialog(provider)
                st.session_state[f"show_dialog_{provider}"] = False
            
            for i, course in enumerate(courses, 1):
                with st.expander(f"📚 {course['name']}", expanded=False):
                    # Compact two-column layout
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.markdown(f"**Field:** {course['field']}")
                        st.markdown(f"**Sub-field:** {course['sub_field']}")
                        st.markdown(f"**Level:** {course['level'].title()}")
                    
                    with col2:
                        st.markdown(f"**Type:** {course['course_type'].title()}")
                        st.markdown(f"**Duration:** {course['duration']}")
                        
                        # Format budget display
                        budget_display = course['budget']
                        if budget_display == 'free':
                            budget_display = 'Free'
                        elif budget_display == '200000+':
                            budget_display = 'LKR 200,000+'
                        else:
                            if '-' in budget_display:
                                low, high = budget_display.split('-')
                                budget_display = f"LKR {int(low):,} - {int(high):,}"
                        st.markdown(f"**Budget:** {budget_display}")
                    
                    st.markdown(f"_{course['description']}_")


@st.dialog("💬 Negotiate with Agent", width="large")
def negotiate_dialog(provider):
    """Dialog for negotiating with an agent using LLM"""
    st.markdown(f"### Chat with {provider} Agent")
    
    # Initialize chat history for this agent in session state
    history_key = f"chat_history_{provider}"
    if history_key not in st.session_state:
        st.session_state[history_key] = []
    
    # Container for chat messages
    chat_container = st.container()
    
    with chat_container:
        # Display chat history
        for message in st.session_state[history_key]:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
    
    # Chat input
    if prompt := st.chat_input(f"Ask {provider} Agent..."):
        # Get agent metadata
        metadata = AGENT_METADATA.get(provider, {})
        
        # Create system prompt with agent metadata
        system_prompt = f"""You are the {metadata.get('name', provider + ' Agent')}, a helpful and professional customer service representative.

Your role: {metadata.get('description', 'Assist users with course-related inquiries')}

Key features you offer:
{chr(10).join(['- ' + feature for feature in metadata.get('features', [])])}

Financial Aid/Scholarships: {metadata.get('financial_aid', 'Not available')}

Refund Policy: {metadata.get('refund_policy', 'Standard refund policy applies')}

Discounts Available: {metadata.get('discounts', 'Check our website for current promotions')}

Support: {metadata.get('support', 'Customer support available')}

Instructions:
- Be friendly, professional, and helpful
- Answer questions about pricing, discounts, financial aid, and course features
- Use the metadata above to provide accurate information
- If asked about something outside your knowledge, politely say you can connect them with support
- Keep responses concise but informative
- Encourage the user to enroll while being honest about costs and commitments"""

        # Prepare messages for LLM (system + history + new prompt)
        messages = [{"role": "system", "content": system_prompt}]
        
        # Add chat history (limit to last 10 messages to avoid token limits)
        for msg in st.session_state[history_key]:
            messages.append({"role": msg["role"], "content": msg["content"]})
        
        # Add current user message
        messages.append({"role": "user", "content": prompt})
        
        # Get LLM response
        response = get_llm_response(messages)
        
        # Add both user message and assistant response to history
        st.session_state[history_key].append({"role": "user", "content": prompt})
        st.session_state[history_key].append({"role": "assistant", "content": response})
        
        # Keep dialog open by setting flag
        st.session_state[f"show_dialog_{provider}"] = True
        st.rerun()


def main():
    """Main Streamlit application"""
    st.set_page_config(
        page_title="Course Marketplace - Multi-Agent System",
        page_icon="🎓",
        layout="wide"
    )
    
    st.markdown("### <span style='color: #2ecc71;'>🎓 Course Marketplace | Multi-Agent System</span>", unsafe_allow_html=True)
    
    # Create two columns for form and results
    left_col, right_col = st.columns([1, 1])
    
    # Left column: Form
    with left_col:
        st.markdown("#### 📝 Search Form")
        
        with st.form("course_search_form"):
            # Two columns inside form for compact layout
            form_col1, form_col2 = st.columns(2)
            
            with form_col1:
                field = st.selectbox(
                    "Field",
                    options=["Any", "Technology", "Business", "Design", "Education"]
                )
                
                level = st.selectbox(
                    "Level",
                    options=["Any", "beginner", "intermediate", "expert"]
                )
                
                duration = st.selectbox(
                    "Duration",
                    options=["Any", "1-3 months", "3-6 months", "6+ months"]
                )
            
            with form_col2:
                sub_field = st.selectbox(
                    "Sub-field",
                    options=["Any", "Artificial Intelligence", "Programming", "Web Development", 
                            "Data Science", "Cloud Computing", "Computer Science", "Autonomous Systems",
                            "Finance", "Marketing", "Analytics", "Graphic Design", "UI/UX",
                            "Mathematics", "Languages"]
                )
                
                course_type = st.selectbox(
                    "Course Type",
                    options=["Any", "course", "specialization", "nanodegree", "bootcamp", 
                            "certification", "tutoring", "mentorship"]
                )
                
                budget = st.selectbox(
                    "Budget (LKR)",
                    options=["Any", "free", "5000-20000", "20000-50000", "50000-100000", 
                            "100000-200000", "200000+"]
                )
            
            submit_button = st.form_submit_button("🔍 Search Courses", use_container_width=True)
        
        # Handle form submission and display agents involved below form
        if submit_button:
            # Create user request dictionary
            user_request = {
                "field": field if field != "Any" else "",
                "sub_field": sub_field if sub_field != "Any" else "",
                "level": level if level != "Any" else "",
                "course_type": course_type if course_type != "Any" else "",
                "duration": duration if duration != "Any" else "",
                "budget": budget if budget != "Any" else "",
                "timestamp": datetime.now().isoformat()
            }
            
            # Save user request to JSON
            base_dir = os.path.dirname(os.path.abspath(__file__))
            user_json_path = os.path.join(base_dir, 'data/request/user.json')
            with open(user_json_path, 'w') as f:
                json.dump({"user_request": user_request}, f, indent=2)
            
            # Display loading message
            with st.spinner("🤖 Coordinator Agent is querying Resource Agents via SPADE..."):
                print("\n" + "="*60)
                print("[DEBUG] NEW REQUEST INITIATED")
                print("="*60)
                
                # Use SPADE agents to match courses
                results = match_courses_logic(user_request)
                
                print("="*60)
                print("[DEBUG] REQUEST COMPLETED")
                print("="*60 + "\n")
            
            # Store results in session state so they persist across reruns
            st.session_state['search_results'] = results
        
        # Display agents involved below form in left column (check session state)
        if 'search_results' in st.session_state and st.session_state['search_results']:
                results = st.session_state['search_results']
                st.markdown("#### 🔄 Agents Involved in This Request")
                
                # Extract resource agents that responded
                resource_agents = [result['provider'] for result in results]
                
                # Display User Agent box
                st.markdown("""
                <div style='background-color: #e8f5e9; padding: 12px; border-radius: 8px; margin-bottom: 10px; border-left: 4px solid #4caf50;'>
                    <strong style='color: #2e7d32;'>👤 User Agent (Request)</strong>
                </div>
                """, unsafe_allow_html=True)
                
                # Display Coordinator Agent box
                st.markdown("""
                <div style='background-color: #fff3e0; padding: 12px; border-radius: 8px; margin-bottom: 10px; border-left: 4px solid #ff9800;'>
                    <strong style='color: #e65100;'>🧠 Coordinator Agent</strong>
                </div>
                """, unsafe_allow_html=True)
                
                # Display each resource agent that responded in separate boxes
                for agent in resource_agents:
                    st.markdown(f"""
                    <div style='background-color: #e3f2fd; padding: 12px; border-radius: 8px; margin-bottom: 10px; border-left: 4px solid #2196f3;'>
                        <strong style='color: #0d47a1;'>📚 {agent} Agent (Resource)</strong>
                    </div>
                    """, unsafe_allow_html=True)
    
    # Right column: Agent Responses
    with right_col:
        st.markdown("#### 🤖 Agent Responses")
        
        # Display results from session state if available
        if 'search_results' in st.session_state and st.session_state['search_results']:
            display_agent_responses(st.session_state['search_results'])
        else:
            st.info("👈 Fill out the form and click 'Search Courses' to see agent responses")


if __name__ == "__main__":
    main()
