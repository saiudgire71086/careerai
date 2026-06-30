from openai.types.responses import response
from openai import OpenAI
import json
import os
from dotenv import load_dotenv

load_dotenv()
# Using Gemini's free API which is 100% compatible with the OpenAI library
client = OpenAI(
    api_key=os.environ.get("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

def analyze_resume(resume_text, user_goal):
    prompt = f"""
Evaluate the resume based on the user's goal.
User Goal: {user_goal}

STRICT RULES:
- Extract only relevant skills for this goal
- REMOVE irrelevant tools [excels for backend etc]
- Identify real goal
- Generate roadmap only for missing fields
- Make output DIFFERNT based on goal

Return only JSON:
{{
    "skills":[],
    "missing_skills":[],
    "roadmap":[],
    "interview_questions":[String]
}}

Resume:
{resume_text}
"""
    try:
        response = client.chat.completions.create(
            model="gemini-2.5-flash",
            temperature=0.3,
            messages=[
                {"role":"system", "content": "You're a strict hiring manager."},
                {"role":"user", "content": prompt}
            ],
        )
        content = response.choices[0].message.content.strip()
        start = content.find("{")
        end = content.rfind("}")

        if start == -1 or end == -1:
            raise ValueError("No JSON found in response")

        json_str = content[start:end+1]
        return json.loads(json_str)

    except Exception as e:
        return {
            "skills":[],
            "missing_skills":[],
            "roadmap":[],
            "interview_questions":[],
            "error":str(e)
        }
