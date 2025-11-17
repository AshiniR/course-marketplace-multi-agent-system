import json
import asyncio
from spade.agent import Agent
from spade.behaviour import OneShotBehaviour
from spade.message import Message


class CoordinatorAgent(Agent):
    """Coordinator Agent - Routes user requests to resource agents and collects responses"""
    
    def __init__(self, jid, password, resource_agents):
        super().__init__(jid, password)
        self.resource_agents = resource_agents
        self.responses = []
    
    class CoordinateBehaviour(OneShotBehaviour):
        async def run(self):
            # Get user request from agent's storage
            user_request = self.agent.get("user_request")
            
            if user_request:
                print(f"[COORDINATOR] 📋 Processing user request")
                print(f"[COORDINATOR] 📡 Broadcasting to {len(self.agent.resource_agents)} resource agents...")
                
                # Broadcast request to all resource agents
                for agent_jid in self.agent.resource_agents:
                    msg = Message(to=agent_jid)
                    msg.body = json.dumps(user_request)
                    await self.send(msg)
                    print(f"[COORDINATOR] 📤 Sent request to {agent_jid}")
                
                # Collect responses from resource agents
                responses = []
                timeout = 5  # seconds
                start_time = asyncio.get_event_loop().time()
                
                print(f"[COORDINATOR] ⏳ Waiting for responses (timeout: {timeout}s)...")
                
                while (asyncio.get_event_loop().time() - start_time) < timeout:
                    msg = await self.receive(timeout=1)
                    if msg:
                        response_data = json.loads(msg.body)
                        responses.append(response_data)
                        print(f"[COORDINATOR] 📥 Received response from {msg.sender} - {response_data['provider']}")
                
                print(f"[COORDINATOR] ✅ Collected {len(responses)} responses")
                
                # Store responses
                self.agent.set("responses", responses)
    
    async def setup(self):
        """Setup the agent behavior"""
        pass
    
    async def coordinate_request(self, user_request):
        """Public method to initiate coordination"""
        self.set("user_request", user_request)
        self.set("responses", [])  # Initialize responses
        b = self.CoordinateBehaviour()
        self.add_behaviour(b)
        
        # Wait for behavior to complete
        await asyncio.sleep(6)
        
        # Return collected responses
        return self.get("responses")
