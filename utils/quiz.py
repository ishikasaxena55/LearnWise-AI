
import json
import re

from utils.ai import get_ai_response


def _parse_questions(response, number):
    """Extract and validate MCQs from the AI response."""

    if not response or not isinstance(response, str):
        return None

    cleaned = response.strip()

    cleaned = re.sub(
        r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE
    )
    cleaned = re.sub(r"\s*```$", "", cleaned)

    start = cleaned.find("{")
    end = cleaned.rfind("}")

    if start == -1 or end == -1 or end <= start:
        return None

    try:
        data = json.loads(cleaned[start:end + 1])
    except json.JSONDecodeError:
        return None

    if not isinstance(data, dict):
        return None

    questions = data.get("questions", [])

    if not isinstance(questions, list):
        return None

    valid_questions = []
    seen_questions = set()

    for question in questions:

        if not isinstance(question, dict):
            continue

        question_text = question.get("question")
        options = question.get("options")
        answer = str(question.get("answer", "")).strip().upper()
        explanation = question.get("explanation")

        if not isinstance(question_text, str) or not question_text.strip():
            continue

        if not isinstance(options, dict):
            continue

        if not all(
            key in options
            and isinstance(options[key], str)
            and options[key].strip()
            for key in ["A", "B", "C", "D"]
        ):
            continue

        if answer not in ["A", "B", "C", "D"]:
            continue

        if not isinstance(explanation, str) or len(explanation.strip()) < 15:
            continue

        question_key = question_text.strip().lower()

        if question_key in seen_questions:
            continue

        seen_questions.add(question_key)

        valid_questions.append({
            "question": question_text.strip(),
            "options": {
                "A": options["A"].strip(),
                "B": options["B"].strip(),
                "C": options["C"].strip(),
                "D": options["D"].strip()
            },
            "answer": answer,
            "explanation": explanation.strip()
        })

    if len(valid_questions) < number:
        return None

    return valid_questions[:number]


def generate_quiz(topic, difficulty, number=5):

    difficulty_instructions = {
        "Easy": (
            "Use basic concepts, simple language and beginner-friendly questions."
        ),
        "Medium": (
            "Use conceptual questions requiring understanding, application "
            "and logical thinking."
        ),
        "Hard": (
            "Use challenging, advanced and analytical questions. Include "
            "tricky concepts, scenario-based problems and application of "
            "knowledge. Avoid simple definition-based questions."
        )
    }

    difficulty_rule = difficulty_instructions.get(
        difficulty,
        difficulty_instructions["Medium"]
    )

    prompt = f"""
You are LearnWise AI, an expert university-level examination question setter
and subject teacher.

Create EXACTLY {number} multiple-choice questions.

Topic: {topic}
Difficulty: {difficulty}

DIFFICULTY:
{difficulty_rule}

STRICT QUESTION RULES:
1. Generate exactly {number} questions.
2. Every question must have four options: A, B, C and D.
3. Only one option must be correct.
4. The answer must be A, B, C or D.
5. Questions must be technically accurate.
6. Do not repeat questions.
7. Keep every question relevant to the given topic.
8. Hard questions must test advanced understanding and reasoning.

VERY IMPORTANT EXPLANATION RULES:
1. Every question MUST have an explanation.
2. Explain WHY the selected correct option is correct.
3. Explain the underlying concept in simple educational language.
4. For algorithm questions, explain the logic and time complexity
   wherever relevant.
5. For numerical or scenario-based questions, explain the steps.
6. Each explanation should contain approximately 2 to 4 useful sentences.
7. Avoid one-line or vague explanations.
8. Make explanations understandable to a college student.

Return ONLY valid JSON. Do not include Markdown or extra text.

Required format:
{{
  "questions": [
    {{
      "question": "Question text",
      "options": {{
        "A": "Option A",
        "B": "Option B",
        "C": "Option C",
        "D": "Option D"
      }},
      "answer": "A",
      "explanation": "Detailed explanation of the correct answer."
    }}
  ]
}}
"""

    for attempt in range(2):

        response = get_ai_response(prompt)

        questions = _parse_questions(response, number)

        if questions is not None:
            return questions

        prompt += f"""

IMPORTANT:
Your previous response was incomplete or invalid.

Generate a fresh response with exactly {number} complete MCQs.
Every question must include four options, one correct answer,
and a detailed explanation of at least 2 sentences.

Return valid JSON only.
"""

    return None
