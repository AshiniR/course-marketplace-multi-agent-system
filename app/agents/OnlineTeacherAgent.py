import json
import os
from spade.agent import Agent
from spade.behaviour import CyclicBehaviour
from spade.message import Message


class OnlineTeacherAgent(Agent):
    """Online Teacher Resource Agent - Offers tutoring/mentorship based on user requirements"""
    
    class ReceiveRequestBehaviour(CyclicBehaviour):
        async def run(self):
            # Wait for message from coordinator
            msg = await self.receive(timeout=10)
            if msg:
                print(f"[ONLINE TEACHER] 📨 Received request from {msg.sender}")
                # Parse user request
                user_request = json.loads(msg.body)
                print(f"[ONLINE TEACHER] 🔍 Searching knowledge base for matches...")
                
                # Load Online Teacher knowledge base
                base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                data_path = os.path.join(base_dir, 'data/resource/online_teacher.json')
                with open(data_path, 'r') as f:
                    teacher_data = json.load(f)
                
                # Match courses based on user requirements
                matching_courses = self.match_courses(user_request, teacher_data['courses'])
                
                if matching_courses:
                    print(f"[ONLINE TEACHER] ✅ Found {len(matching_courses)} matching courses")
                    # Send response back to coordinator
                    response = Message(to=str(msg.sender))
                    response.body = json.dumps({
                        'provider': 'Online Teacher',
                        'courses': matching_courses
                    })
                    await self.send(response)
                    print(f"[ONLINE TEACHER] 📤 Response sent to coordinator")
                else:
                    print(f"[ONLINE TEACHER] ❌ No matching courses found")
        
        def match_courses(self, user_request, courses):
            """Logic-based matching of courses to user requirements"""
            matching = []
            
            for course in courses:
                match = True
                
                # Check field
                if user_request.get('field') and user_request['field'].lower() != course['field'].lower():
                    match = False
                
                # Check sub_field
                if user_request.get('sub_field') and user_request['sub_field'].lower() != course['sub_field'].lower():
                    match = False
                
                # Check level
                if user_request.get('level') and user_request['level'].lower() != course['level'].lower():
                    match = False
                
                # Check course_type
                if user_request.get('course_type') and user_request['course_type'].lower() != course['course_type'].lower():
                    match = False
                
                # Check duration
                if user_request.get('duration') and user_request['duration'] != course['duration']:
                    match = False
                
                # Check budget
                if user_request.get('budget') and user_request['budget'] != course['budget']:
                    match = False
                
                if match:
                    matching.append(course)
            
            return matching
    
    async def setup(self):
        """Setup the agent behavior"""
        b = self.ReceiveRequestBehaviour()
        self.add_behaviour(b)
