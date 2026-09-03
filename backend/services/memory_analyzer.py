import json
import re
from typing import Any

from services.ollama_service import get_ollama_reply


MEMORY_ANALYZER_PROMPT = """
You are the long-term memory analyzer for a personal AI assistant named R0N1N.

Your job is to identify personal facts about the user that could be useful
in a future conversation.

IMPORTANT:
A clearly stated personal fact should normally be saved, even when it seems
casual or has low importance.

Save personal facts such as:
- Favorites and preferences
- Likes and dislikes
- Career goals
- Education
- Family information
- Important relationships
- Long-term projects
- Skills
- Achievements
- Health information that may help personalize future assistance
- Vehicles owned or regularly used
- Technology owned or regularly used
- Recurring routines
- Long-term plans
- Personal location information at the city or general-region level

Examples that MUST be saved:

User: "My favorite movie is John Wick."
Response:
{
  "should_save": true,
  "key": "favorite_movie",
  "value": "The user's favorite movie is John Wick.",
  "category": "preference",
  "importance": 3.0
}

User: "I want to become a cybersecurity professional."
Response:
{
  "should_save": true,
  "key": "career_goal",
  "value": "The user wants to become a cybersecurity professional.",
  "category": "career",
  "importance": 8.0
}

User: "I drive a 2009 Ford Expedition."
Response:
{
  "should_save": true,
  "key": "vehicle",
  "value": "The user drives a 2009 Ford Expedition.",
  "category": "vehicle",
  "importance": 5.0
}

Do not save:
- Greetings
- Small talk containing no personal fact
- Temporary actions such as going to the store right now
- One-time status updates
- Questions that reveal no personal information
- General facts that are not about the user
- Passwords
- Authentication codes
- Social Security numbers
- Financial account or payment-card numbers

Example that must NOT be saved:

User: "Hello, how are you today?"
Response:
{
  "should_save": false,
  "key": "",
  "value": "",
  "category": "",
  "importance": 1.0
}

Return only one valid JSON object using this exact structure:

{
  "should_save": true,
  "key": "short_snake_case_key",
  "value": "A clear factual statement about the user.",
  "category": "category_name",
  "importance": 1.0
}

Rules:
- should_save must be a JSON boolean: true or false.
- Save explicit personal preferences such as favorite movies, games, foods,
  music, colors, hobbies, and entertainment.
- If should_save is false, use empty strings for key, value, and category.
- Importance must be between 1.0 and 10.0.
- A low importance score does not mean the fact should be rejected.
- Use lowercase snake_case for the key.
- Store only one main fact from the message.
- Use one of these categories:
  preference, career, education, family, relationship, project,
  skill, achievement, health, vehicle, technology, routine,
  goal, finance, location, or other.
- Do not include Markdown or code fences.
- Do not explain the decision.
"""


def extract_json_object(text: str) -> dict[str, Any]:
    """
    Extract a JSON object from the model response.

    This also handles cases where the model accidentally wraps JSON
    in Markdown code fences or includes a small amount of extra text.
    """

    cleaned_text = text.strip()

    cleaned_text = re.sub(
        r"^```(?:json)?\s*",
        "",
        cleaned_text,
        flags=re.IGNORECASE,
    )

    cleaned_text = re.sub(
        r"\s*```$",
        "",
        cleaned_text,
    )

    try:
        result = json.loads(cleaned_text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned_text, flags=re.DOTALL)

        if not match:
            raise ValueError(
                "The memory analyzer did not return a JSON object."
            )

        result = json.loads(match.group(0))

    if not isinstance(result, dict):
        raise ValueError(
            "The memory analyzer response must be a JSON object."
        )

    return result


def normalize_key(key: str) -> str:
    """
    Convert a memory key into lowercase snake_case.
    """

    cleaned_key = key.strip().lower()
    cleaned_key = re.sub(r"[^a-z0-9]+", "_", cleaned_key)
    cleaned_key = cleaned_key.strip("_")

    return cleaned_key[:200]


def analyze_memory_candidate(user_message: str) -> dict[str, Any]:
    """
    Analyze a user message and decide whether it should become a memory.
    """

    cleaned_message = user_message.strip()

    if not cleaned_message:
        return {
            "should_save": False,
            "key": "",
            "value": "",
            "category": "",
            "importance": 1.0,
        }

    messages = [
        {
            "role": "system",
            "content": MEMORY_ANALYZER_PROMPT,
        },
        {
            "role": "user",
            "content": cleaned_message,
        },
    ]

    response = get_ollama_reply(
        model="llama3",
        messages=messages,
    )

    result = extract_json_object(response)

    should_save = bool(result.get("should_save", False))

    if not should_save:
        return {
            "should_save": False,
            "key": "",
            "value": "",
            "category": "",
            "importance": 1.0,
        }

    key = normalize_key(str(result.get("key", "")))
    value = str(result.get("value", "")).strip()
    category = normalize_key(str(result.get("category", "other")))

    try:
        importance = float(result.get("importance", 1.0))
    except (TypeError, ValueError):
        importance = 1.0

    importance = max(1.0, min(importance, 10.0))

    if not key or not value:
        return {
            "should_save": False,
            "key": "",
            "value": "",
            "category": "",
            "importance": 1.0,
        }

    return {
        "should_save": True,
        "key": key,
        "value": value,
        "category": category or "other",
        "importance": importance,
    }