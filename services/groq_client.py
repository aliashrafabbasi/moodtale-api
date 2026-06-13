from groq import APIConnectionError, APIStatusError, Groq
from fastapi import HTTPException


def groq_chat_completion(client: Groq, **kwargs) -> str:
    try:
        response = client.chat.completions.create(**kwargs)
        return response.choices[0].message.content
    except APIStatusError as e:
        if e.status_code in (413, 429):
            raise HTTPException(
                status_code=429,
                detail="Request too large or rate limit reached. Try a shorter message.",
            ) from e
        raise HTTPException(
            status_code=502,
            detail="Story generation failed. Please try again.",
        ) from e
    except APIConnectionError as e:
        raise HTTPException(
            status_code=503,
            detail="AI service unavailable. Please try again later.",
        ) from e
