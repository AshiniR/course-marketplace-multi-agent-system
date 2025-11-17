import os
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def get_llm_response(messages, model="gpt-4o-mini", temperature=0.7):
    """
    Get response from OpenAI LLM
    
    Args:
        messages: List of message dictionaries with 'role' and 'content'
        model: OpenAI model to use (default: gpt-4o-mini)
        temperature: Response randomness (0-1)
    
    Returns:
        String response from LLM
    """
    try:
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error: {str(e)}"


# Agent metadata for negotiations
AGENT_METADATA = {
    "Coursera": {
        "name": "Coursera Agent",
        "description": "Coursera is a leading online learning platform offering courses, specializations, and degrees from top universities worldwide.",
        "features": [
            "Financial aid available for learners who cannot afford course fees",
            "7-day free trial for most specializations",
            "Certificates from top universities like Stanford, Yale, and Google",
            "Flexible learning schedules with self-paced courses",
            "Mobile app for learning on-the-go",
            "Career support and job placement assistance",
            "Subscription model: Coursera Plus for unlimited access"
        ],
        "financial_aid": "Yes - Financial aid applications reviewed within 15 days. Up to 100% fee waiver available for eligible learners.",
        "refund_policy": "Full refund within 14 days if not satisfied",
        "discounts": "Institutional partnerships may offer discounted rates. Check with your employer or university.",
        "support": "24/7 learner support via help center and community forums"
    },
    "Udemy": {
        "name": "Udemy Agent",
        "description": "Udemy is a global marketplace for learning and teaching online with over 200,000 courses.",
        "features": [
            "Lifetime access to purchased courses",
            "30-day money-back guarantee",
            "Downloadable resources and materials",
            "Mobile and TV access included",
            "Completion certificates for all courses",
            "Frequent sales and discounts (up to 90% off)",
            "No subscription required - pay per course"
        ],
        "financial_aid": "No formal financial aid program, but frequent sales make courses very affordable (often LKR 2,000-5,000)",
        "refund_policy": "30-day money-back guarantee, no questions asked",
        "discounts": "Regular sales events - courses often discounted from LKR 20,000 to LKR 2,000. Watch for seasonal sales.",
        "support": "Instructor Q&A, community discussions, and customer support"
    },
    "Udacity": {
        "name": "Udacity Agent",
        "description": "Udacity focuses on tech skills and nanodegree programs designed with industry leaders.",
        "features": [
            "Industry-designed curriculum with companies like Google, AWS, IBM",
            "Real-world projects reviewed by experts",
            "Career services including resume review, LinkedIn optimization, GitHub portfolio",
            "Job guarantee programs available for select nanodegrees",
            "Mentorship and technical support",
            "Flexible payment plans available",
            "Scholarship opportunities for underrepresented groups"
        ],
        "financial_aid": "Yes - Scholarship programs available. Also offers monthly payment plans to reduce upfront costs.",
        "refund_policy": "7-day money-back guarantee from enrollment date",
        "discounts": "Corporate partnerships and scholarship programs. Payment plans available to split costs over 3-4 months.",
        "support": "1-on-1 mentorship, technical mentor support, and career coaching"
    },
    "Online Teacher": {
        "name": "Online Teacher Agent",
        "description": "Personalized one-on-one tutoring and mentorship with experienced educators.",
        "features": [
            "Customized learning plans tailored to your goals",
            "Flexible scheduling - book sessions at your convenience",
            "1-on-1 live sessions via video call",
            "Direct access to experienced tutors and mentors",
            "Homework help and exam preparation",
            "Progress tracking and regular feedback",
            "No long-term commitments - pay per session"
        ],
        "financial_aid": "Package discounts available - buy 10 sessions, get 2 free. Student discounts (15%) for verified students.",
        "refund_policy": "Cancel any session 24 hours in advance for full refund",
        "discounts": "Bulk session packages save 20%. Referral discounts available. Student ID holders get 15% off.",
        "support": "Direct communication with tutor via messaging, email support for scheduling"
    }
}
