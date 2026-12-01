import time
import json
from google import genai

from app.config import GEMINI_API_KEY, GEMINI_MODEL
from app.database import (
    get_all_memories,
    get_all_conversation_summaries,
    save_memory,
    save_conversation_summary
)

client = genai.Client(api_key=GEMINI_API_KEY)


def get_memory_context():
    """Retrieve long-term memories and previous conversation summaries."""

    memories = get_all_memories()
    summaries = get_all_conversation_summaries()

    context = ""

    if memories:
        context += "\nIMPORTANT PERSONAL MEMORIES:\n"

        for memory in memories:
            context += (
                f"- {memory['memory_key']}: "
                f"{memory['memory_value']}\n"
            )

    if summaries:
        context += "\nPREVIOUS CONVERSATIONS:\n"

        for summary in summaries[:10]:
            context += (
                f"- {summary['title']}: "
                f"{summary['summary']}\n"
            )

    return context


def extract_and_save_memories(user_message: str):
    """Extract important personal information and save it."""

    prompt = f"""
    Identify important personal facts explicitly shared by the user.

    Examples:
    - Name
    - Education
    - Career goals
    - Skills
    - Learning interests
    - Long-term preferences

    Do not save temporary questions, guesses or sensitive information.

    Return ONLY valid JSON in this format:
    {{
        "memories": {{
            "name": "Arun",
            "education": "B.Tech IT"
        }}
    }}

    If there are no important personal facts, return:
    {{"memories": {{}}}}

    User message:
    {user_message}
    """

    try:
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt
        )

        result = json.loads(response.text)

        memories = result.get("memories", {})

        for key, value in memories.items():

            if isinstance(value, str) and value.strip():
                save_memory(key, value.strip())

    except Exception as error:
        print(f"Memory extraction error: {error}")


def get_ai_response(user_message: str, chat_history=None) -> str:
    """Generate an AI response using conversation and long-term memory."""

    if not user_message.strip():
        return "Please ask me something."

    contents = []

    # Retrieve long-term memory
    memory_context = get_memory_context()

    system_context = """
    You are AIRA, a helpful personal AI assistant.

    Remember relevant information from previous conversations.
    Use personal memories when answering questions.
    If the user asks about something you do not remember, be honest.
    Never invent personal details.
    """

    if memory_context:
        system_context += "\n" + memory_context

    contents.append({
        "role": "user",
        "parts": [{
            "text": (
                "INTERNAL CONTEXT - Use this information to answer "
                "the user's questions. Do not treat it as a new request.\n"
                + system_context
            )
        }]
    })

    contents.append({
        "role": "model",
        "parts": [{
            "text": "I will use the relevant context to assist the user."
        }]
    })

    # Previous messages from current conversation
    if chat_history:
        for message in chat_history:

            role = message["role"]

            if role == "assistant":
                role = "model"

            if role not in ["user", "model"]:
                continue

            contents.append({
                "role": role,
                "parts": [{"text": message["content"]}]
            })

    # Current message
    contents.append({
        "role": "user",
        "parts": [{"text": user_message}]
    })

    # Generate response with retry
    for attempt in range(4):

        try:
            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=contents
            )

            if response.text:

                # Save important personal details
                extract_and_save_memories(user_message)

                return response.text

            return "Sorry, I could not generate a response."

        except Exception as error:

            error_message = str(error)

            if "503" in error_message or "UNAVAILABLE" in error_message:

                if attempt < 3:
                    wait_time = 2 ** (attempt + 1)

                    print(
                        f"Gemini overloaded. Retrying in {wait_time} seconds..."
                    )

                    time.sleep(wait_time)
                    continue

                return "Gemini AI is currently busy. Please try again later."

            print(f"Gemini API Error: {error}")

            return "Sorry, something went wrong while processing your request."

    return "Please try again later."

def update_conversation_summary(chat_id, messages):
    """Generate and save a conversation summary."""

    if not messages:
        return

    conversation_text = "\n".join(
        f"{message['role']}: {message['content']}"
        for message in messages
    )

    prompt = f"""
    Summarize this conversation for future reference.

    Preserve important information such as:
    - User's interests and goals
    - Topics discussed
    - Learning progress
    - Important decisions
    - Ongoing projects
    - Unresolved tasks

    Keep the summary concise and factual.
    Do not invent information.

    Conversation:
    {conversation_text}
    """

    try:
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt
        )

        if response.text:
            save_conversation_summary(
                chat_id,
                response.text.strip()
            )

    except Exception as error:
        print(f"Conversation summary error: {error}")