import json

import requests
from django.conf import settings

OPENROUTER_CHAT_COMPLETIONS_URL = "https://openrouter.ai/api/v1/chat/completions"


class AIProviderError(Exception):
    pass


def generate_json(system_prompt: str, user_prompt: str) -> dict:
    api_key = settings.OPENROUTER_API_KEY

    if not api_key:
        raise AIProviderError(
            "OpenRouter API key is not configured. Add OPENROUTER_API_KEY to .env."
        )

    payload = {
        "model": settings.OPENROUTER_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.5,
    }

    try:
        response = requests.post(
            OPENROUTER_CHAT_COMPLETIONS_URL,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "X-Title": "Vidsyra",
            },
            json=payload,
            timeout=120,
        )

        response.raise_for_status()
        result = response.json()

    except requests.exceptions.Timeout as exc:
        raise AIProviderError("AI generation timed out.") from exc

    except requests.exceptions.HTTPError as exc:
        try:
            error_data = response.json()
            message = error_data.get("error", {}).get(
                "message",
                "OpenRouter API request failed.",
            )
        except (ValueError, AttributeError):
            message = "OpenRouter API request failed."

        raise AIProviderError(message) from exc

    except requests.exceptions.RequestException as exc:
        raise AIProviderError("Unable to communicate with the AI provider.") from exc

    except ValueError as exc:
        raise AIProviderError("The AI provider returned an invalid response.") from exc

    try:
        content = result["choices"][0]["message"]["content"]

        if not isinstance(content, str) or not content.strip():
            raise ValueError("Empty AI response.")

        content = content.strip()

        # Handle models that wrap JSON in Markdown code fences.
        if content.startswith("```"):
            content = content.split("\n", 1)[-1]
            if content.endswith("```"):
                content = content[:-3].strip()

        generated_data = json.loads(content)

        if not isinstance(generated_data, dict):
            raise TypeError("Expected a JSON object.")

        return generated_data

    except (KeyError, IndexError, TypeError, ValueError) as exc:
        raise AIProviderError(
            "The AI provider returned an invalid blog response."
        ) from exc
