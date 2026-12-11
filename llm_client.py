"""Send the podcast prompt to OpenAI and return the generated script."""
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import (
    APIConnectionError,
    APITimeoutError,
    AuthenticationError,
    OpenAI,
    OpenAIError,
    RateLimitError,
)

from output_writer import clean_script, count_words, save_invalid_script, save_script, validate_script
from prompt_builder import CONTEXT_PATH, build_prompt
from source_loader import load_source


# Keep model settings in one place so the app and output writer can reuse them.
MODEL = "gpt-4o-mini"
TEMPERATURE = 0.4   # natural conversation, but fewer ignored rules than 0.7


def generate_script(messages: list[dict[str, str]]) -> str | None:
    """Send chat messages to OpenAI and return the generated script, or None on failure."""
    # Load credentials from .env and fail clearly before creating an API client.
    load_dotenv()
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("✗ OPENAI_API_KEY is missing. Add it to your environment or .env file.")
        return None

    try:
        # Disable hidden SDK retries so each failure is reported by this function.
        client = OpenAI(api_key=api_key, max_retries=0)
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=TEMPERATURE,
        )
    except AuthenticationError:
        print("✗ OpenAI authentication failed. Check that OPENAI_API_KEY is valid.")
        return None
    except RateLimitError:
        print("✗ OpenAI rate limit reached. Wait briefly and try again.")
        return None
    except APITimeoutError:
        print("✗ The OpenAI request timed out. Try again.")
        return None
    except APIConnectionError:
        print("✗ Could not connect to OpenAI. Check your network and try again.")
        return None
    except OpenAIError:
        print("✗ The OpenAI request failed. Check the API status and your request settings.")
        return None

    # A successful HTTP response can still contain no usable text.
    if not response.choices or not response.choices[0].message.content:
        print("✗ OpenAI returned an empty response. Try again.")
        return None

    return response.choices[0].message.content


def generate_valid_script(messages: list[dict[str, str]]) -> str | None:
    """Generate a script, check it, and ask the model ONCE to fix it if the check fails.

    Returns a script that passes validate_script, or None (with a clear message).
    """
    script = generate_script(messages)
    if script is None:
        return None
    script = clean_script(script)

    errors, warnings = validate_script(script)
    if errors:
        print("⚠ Output does not match the requested format; asking the model to fix it once:")
        for error in errors:
            print(f"   - {error}")
        # Show the model its own answer plus the exact problems, then retry once.
        retry_messages = [
            *messages,
            {"role": "assistant", "content": script},
            {"role": "user", "content": (
                "Rewrite the script so it follows every rule. Fix these problems:\n- "
                + "\n- ".join(errors)
                + "\nReturn only the corrected script."
            )},
        ]
        script = generate_script(retry_messages)
        if script is None:
            return None
        script = clean_script(script)
        errors, warnings = validate_script(script)
        if errors:
            print("✗ Output format invalid after one retry:")
            for error in errors:
                print(f"   - {error}")
            save_invalid_script(script, errors)
            return None

    for warning in warnings:
        print(f"⚠ {warning}")
    print(f"✓ Script passed the format check ({count_words(script)} spoken words).")
    return script


def main() -> None:
    """Build a prompt from the saved context, generate a valid script, print and save it."""
    # Guide the user to complete the earlier steps if the context file is absent.
    if not CONTEXT_PATH.exists():
        raise FileNotFoundError(
            f"Source context not found: {CONTEXT_PATH}. Run context_builder.py first."
        )

    # Reuse the same prompt builder that prints the full prompt in step 6.
    context = CONTEXT_PATH.read_text(encoding="utf-8")
    script = generate_valid_script(build_prompt(context))
    if script:
        print()
        print(script)
        print()
        # The header needs the article's title, source, URL and date.
        save_script(script, load_source(), MODEL)


if __name__ == "__main__":
    # Support an end-to-end prompt call with `python llm_client.py`.
    main()
