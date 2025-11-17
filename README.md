# Online Course Marketplace - Multi-Agent System

A logic-based multi-agent system for an online course marketplace using SPADE framework and Streamlit.

## Architecture

This system uses a **Request-Coordinator-Resource** multi-agent architecture:

- **User Agent**: The user interacting through the UI
- **Coordinator Agent**: System coordinator that routes requests
- **Resource Agents**: 
  - CourseraAgent
  - UdemyAgent
  - UdacityAgent
  - OnlineTeacherAgent

## Project Structure

```
app/
├── data/
│   ├── request/
│   │   └── user.json              # User request storage
│   ├── coordinator/
│   │   └── coordinator.json       # Coordinator configuration
│   └── resource/
│       ├── coursera.json          # Coursera course catalog
│       ├── udemy.json             # Udemy course catalog
│       ├── udacity.json           # Udacity course catalog
│       └── online_teacher.json    # Online teacher offerings
├── agents/
│   ├── CoordinatorAgent.py        # Coordinator agent implementation
│   ├── CourseraAgent.py           # Coursera resource agent
│   ├── UdemyAgent.py              # Udemy resource agent
│   ├── UdacityAgent.py            # Udacity resource agent
│   └── OnlineTeacherAgent.py      # Online teacher resource agent
└── main.py                        # Streamlit UI application
```

## Features

- **Field Selection**: Technology, Business, Design, Education
- **Sub-field Filtering**: AI, Programming, Web Development, Data Science, etc.
- **Level Selection**: Beginner, Intermediate, Expert
- **Course Type**: Course, Specialization, Nanodegree, Bootcamp, Certification, Tutoring, Mentorship
- **Duration**: 1-3 months, 3-6 months, 6+ months
- **Budget (LKR)**: Free, 5,000-20,000, 20,000-50,000, 50,000-100,000, 100,000-200,000, 200,000+

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
cd app
streamlit run main.py
```

## How It Works

1. User fills out the course search form with preferences
2. User request is stored as a dictionary in `user.json`
3. Coordinator Agent receives the request
4. Coordinator broadcasts the request to all Resource Agents
5. Each Resource Agent checks its knowledge base (JSON file)
6. Resource Agents use logic-based matching to find suitable courses
7. Matching courses are sent back to the Coordinator
8. Results are displayed in the UI grouped by provider

## Logic-Based Matching

The system uses pure logic-based matching without LLMs:

- Exact field matching
- Exact sub-field matching
- Level matching (beginner/intermediate/expert)
- Course type matching
- Duration range matching
- Budget range matching

All criteria must match for a course to be recommended.

## Agent Communication

Agents communicate using SPADE's messaging system:
- Messages are JSON-formatted
- Asynchronous communication between agents
- Timeout-based response collection

## Note on XMPP Server

SPADE requires an XMPP server for agent communication. For local testing:
- The UI includes a fallback logic-based matcher that works without SPADE
- For production, set up an XMPP server (e.g., ejabberd, Prosody)
- Update agent JIDs and passwords in `main.py`

## Future Enhancements

- Add more resource agents (edX, LinkedIn Learning, etc.)
- Implement partial matching with scoring
- Add user authentication
- Save user search history
- Add course reviews and ratings
- Implement agent negotiation for best deals
