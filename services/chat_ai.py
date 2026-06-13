from groq import Groq
import os

from services.prompt_loader import (
    build_system_prompt,
    build_initial_user_message,
    build_continuation_user_message,
    enrich_story_emojis,
)
from services.groq_client import groq_chat_completion

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def generate_story_start(mood: str, user_message: str = "", username: str = ""):
    story = groq_chat_completion(
        client,
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "system",
                "content": build_system_prompt(
                    mood, include_continuation=True, username=username
                ),
            },
            {
                "role": "user",
                "content": build_initial_user_message(mood, user_message, username),
            },
        ],
        temperature=0.85,
        max_tokens=800,
    )
    return enrich_story_emojis(story, mood)


def generate_story_continue(
    mood: str,
    history: str,
    user_message: str,
    username: str = "",
    previous_mood: str | None = None,
):
    story = groq_chat_completion(
        client,
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "system",
                "content": build_system_prompt(
                    mood, include_continuation=True, username=username
                ),
            },
            {
                "role": "user",
                "content": build_continuation_user_message(
                    mood, history, user_message, username, previous_mood
                ),
            },
        ],
        temperature=0.85,
        max_tokens=800,
    )
    return enrich_story_emojis(story, mood)
