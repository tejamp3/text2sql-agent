# app/llm/mistral_client.py
"""
This module is the ONLY place in our project that
directly talks to the Mistral LLM via Ollama.

Why isolate it here?
- If we ever want to swap Mistral for GPT-4 or Gemini,
  we only change THIS file. Nothing else in the project changes.
  This is called the 'Abstraction' principle in software engineering.
"""

import ollama
from app.config import settings
from app.logger import get_logger

logger = get_logger(__name__)


def call_llm(prompt: str, system_prompt: str = "") -> str:
    """
    Sends a prompt to Mistral and returns its response as a string.

    Args:
        prompt       : The user's actual question / instruction
        system_prompt: Background instructions that shape how the
                       model behaves (like giving it a job title)
    Returns:
        The model's text response as a plain string.
    """
    logger.info(f"Calling LLM | model={settings.LLM_MODEL} | prompt_len={len(prompt)}")

    try:
        messages = []

        # System prompt sets the model's 'role' and behaviour
        if system_prompt:
            messages.append({
                "role": "system",
                "content": system_prompt
            })

        # User prompt is the actual question
        messages.append({
            "role": "user",
            "content": prompt
        })

        response = ollama.chat(
            model=settings.LLM_MODEL,
            messages=messages,
            options={
                # Lower temperature = more deterministic output
                # For SQL we ALWAYS want 0.1 — we need precise, not creative
                "temperature": settings.LLM_TEMPERATURE,
                "num_predict": settings.LLM_MAX_TOKENS,
            }
        )

        result = response["message"]["content"].strip()
        logger.info(f"LLM response received | response_len={len(result)}")
        return result

    except Exception as e:
        logger.error(f"LLM call failed: {e}")
        raise RuntimeError(f"LLM is not reachable. Is Ollama running? Error: {e}")


def test_llm_connection() -> bool:
    """
    Quick health check — verifies Ollama is running
    and the model is loaded.
    """
    try:
        response = call_llm(
            prompt="Reply with only the word: OK",
            system_prompt="You are a helpful assistant."
        )
        logger.info(f"LLM health check passed. Response: {response}")
        return True
    except Exception as e:
        logger.error(f"LLM health check failed: {e}")
        return False