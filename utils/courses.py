
from utils.ai import get_ai_response


def recommend_courses(interest, skill_level, goal):

    prompt = f"""
    Act as an expert career and learning advisor.

    Student Interest: {interest}
    Current Skill Level: {skill_level}
    Career Goal: {goal}

    Recommend 5 suitable courses or learning resources.

    For each recommendation include:
    1. Course or learning topic name
    2. Skills the student will learn
    3. Why it is useful
    4. Suggested learning duration
    5. A practical project to build

    Keep recommendations beginner-friendly and realistic.
    Do not invent course URLs.

    Format the answer with clear headings and bullet points.
    """

    return get_ai_response(prompt)
