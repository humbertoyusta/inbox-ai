import os
import json
import logging
import traceback
from openai import AsyncOpenAI

from messages_crud import preprocess_and_store_message


logger = logging.getLogger(__name__)
client = AsyncOpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

CLASSIFICATION_SCHEMA = {
    "type": "object",
    "properties": {
        "category": {
            "type": "string",
            "enum": ["meeting", "task", "information", "thought"]
        },
        "entities": {
            "type": "array",
            "items": {
                "type": "string"
            }
        }
    },
    "required": ["category", "entities"]
}

SYSTEM_PROMPT = """You are a message classifier and entity extractor.

Your task is to:
1. Categorize the given message into one of these categories:
   - "meeting": Messages about scheduling, attending, or discussing meetings
   - "task": Messages about work items, todos, assignments, or actions to be taken
   - "information": Messages containing facts, updates, news, or informational content
   - "thought": Messages expressing ideas, opinions, reflections, or personal thoughts

2. Extract relevant entities from the message, including:
   - Dates (any date mentions, deadlines, schedules)
   - Projects (project names, work streams, initiatives)
   - Contacts (people's names, organizations, companies)
   - Keywords (important terms, topics, concepts)

Return your response as JSON with:
- "category": one of the four categories above
- "entities": array of extracted entities as strings

Be concise and accurate. If no entities are found, return an empty array."""


async def classify_and_extract_entities(text: str) -> dict:
    try:
        response = await client.chat.completions.create(
            model="gpt-4.1-nano",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": text}
            ],
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "message_classification",
                    "schema": CLASSIFICATION_SCHEMA
                }
            },
            temperature=0.1
        )

        result = json.loads(response.choices[0].message.content)

        if "category" not in result or "entities" not in result:
            logger.error(f"Invalid response format: {result}")
            return {"category": "information", "entities": []}

        if result["category"] not in ["meeting", "task", "information", "thought"]:
            logger.error(f"Invalid category: {result['category']}")
            result["category"] = "information"

        return result

    except Exception:
        logger.error(f"OpenAI classification failed:\n{traceback.format_exc()}")
        return {"category": "information", "entities": []}


async def preprocess_and_store_text(source: str, content: str) -> int:
    classification_result = await classify_and_extract_entities(content)

    return await preprocess_and_store_message(
        source=source,
        content=content,
        category=classification_result["category"],
        entities=classification_result["entities"]
    )
