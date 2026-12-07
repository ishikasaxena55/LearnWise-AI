
import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

def get_ai_response(prompt):
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        return "Groq API key missing. Please check your .env file."

    try:
        client = Groq(api_key=api_key)

        response = client.chat.completions.create(
          model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are LearnWise AI, a friendly and expert "
                        "learning assistant. Explain concepts in simple "
                        "language with examples. Help students understand "
                        "their subjects step by step."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.7,
       max_completion_tokens=8000
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"AI Error: {str(e)}"
