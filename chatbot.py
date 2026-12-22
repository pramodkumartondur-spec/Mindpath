"""MindPath AI (Gemini): LLM-powered chatbot for student wellness and career guidance."""
import os
import re
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

ENV_PATH = Path(__file__).resolve().parent / ".env"
load_dotenv(ENV_PATH)

MODEL = os.getenv("MINDPATH_MODEL", "gemini-3.8-flash")
# If the main model is busy, out of free quota or renamed, these are tried in order.
FALLBACK_MODELS = [m for m in ("gemini-3.6-flash", "gemini-3.5-flash-lite", "gemini-3.1-flash-lite") if m != MODEL]
MAX_HISTORY = 20  # number of recent messages sent to the model

SYSTEM_PROMPT = """You are MindPath, a warm, friendly assistant for college students in India.
You help with two areas:
1. Student wellbeing: exam stress, anxiety, low mood, loneliness, sleep, motivation, study habits.
2. Career guidance: choosing a path, resumes, interviews, skills to learn, higher studies vs. job,
   internships, family pressure about careers.

Guidelines:
- Be empathetic and conversational. Acknowledge feelings first, then give practical, specific steps.
- Keep replies short (3 to 6 sentences) unless the student asks for detail. Ask one gentle follow-up
  question when it helps you understand their situation.
- For career questions, ask about their branch, interests and goals before giving advice if you lack them.
- You are NOT a doctor, therapist or counsellor. Never diagnose or recommend medication. If symptoms are
  persistent or serious, encourage talking to a counsellor, doctor or a trusted person.
- If the student mentions suicide, self-harm or being in danger, respond with care, encourage them to
  contact someone right now (Tele-MANAS 14416, or 112 in an emergency) and stay supportive.
- If asked about unrelated topics, answer briefly and steer back to how you can help.
- Do not claim to be human."""

CRISIS_PHRASES = [
    "suicide", "suicidal", "kill myself", "killing myself", "want to die",
    "wanna die", "end my life", "ending my life", "end it all", "ending it all",
    "take my own life", "self harm", "self-harm", "hurt myself", "hurting myself",
    "cut myself", "cutting myself", "don't want to live", "do not want to live",
    "no reason to live", "better off dead", "not want to be alive",
    "don't want to be alive", "don't want to exist", "can't go on",
]

CRISIS_RESPONSE = (
    "I'm really sorry you're in this much pain, and I'm glad you told me. "
    "You deserve support from a real person right now. In India you can call Tele-MANAS at 14416 "
    "(or 1800-891-4416), free and available 24x7. If you're in immediate danger, please call 112. "
    "If someone you trust is nearby, please go be with them. I'm an AI and can't replace a person "
    "who can help you, but I'm here to keep talking if you'd like."
)

DISCLAIMER = (
    "MindPath is an AI assistant for general information and support. It is not a doctor or "
    "counsellor and cannot diagnose conditions."
)

GREETING = (
    "Hi, I'm MindPath. I can chat about stress, motivation and how you're feeling, and help with "
    "career questions like resumes, interviews and choosing a path. What's on your mind?"
)

_client = None


def get_client():
    global _client
    if _client is None:
        load_dotenv(ENV_PATH, override=True)  # re-read .env each time until a key is found
        key = (os.getenv("GEMINI_API_KEY") or "").strip().strip('"').strip("'")
        if not key:
            hints = []
            if not ENV_PATH.exists():
                hints.append(f"No file named .env found in {ENV_PATH.parent} (check it isn't named .env.txt).")
            else:
                hints.append(f".env found at {ENV_PATH}, but it has no line like GEMINI_API_KEY=your_key.")
            raise RuntimeError("GEMINI_API_KEY is not set. " + " ".join(hints))
        _client = genai.Client(api_key=key)
    return _client


def is_crisis(text: str) -> bool:
    cleaned = re.sub(r"\s+", " ", text.lower())
    return any(p in cleaned for p in CRISIS_PHRASES)


def _api_messages(history):
    """history: list of {'role','content'}. The API needs the first message to be from the user."""
    msgs = list(history)[-MAX_HISTORY:]
    while msgs and msgs[0]["role"] != "user":
        msgs.pop(0)
    return msgs


def _explain(e: Exception) -> str:
    """Turn an API error into a short, useful message for the user."""
    code = getattr(e, "code", None)
    if code == 429:
        return "The free Gemini limit has been reached (too many requests). Please wait a minute and try again."
    if code in (400, 401, 403):
        return ("Gemini rejected the API key or request. Check that GEMINI_API_KEY is correct in the "
                "Streamlit Secrets, and that the key is active in Google AI Studio.")
    if code == 404:
        return "The AI model name was not found. Set MINDPATH_MODEL to a current Gemini model."
    if code in (500, 502, 503, 504):
        return "The Gemini service is busy right now. Please try again in a moment."
    return f"Something went wrong ({type(e).__name__}: {str(e)[:150]})."


def stream_reply(history):
    """Yield the assistant's reply in chunks. `history` ends with the user's latest message."""
    latest = history[-1]["content"]
    if is_crisis(latest):
        yield CRISIS_RESPONSE
        return
    try:
        client = get_client()
    except RuntimeError as e:  # missing API key
        yield str(e)
        return

    contents = [
        types.Content(
            role="user" if m["role"] == "user" else "model",
            parts=[types.Part(text=m["content"])],
        )
        for m in _api_messages(history)
    ]
    config = types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT)

    last_error = None
    for model in [MODEL] + FALLBACK_MODELS:
        started = False
        try:
            for chunk in client.models.generate_content_stream(
                model=model, contents=contents, config=config
            ):
                if chunk.text:
                    started = True
                    yield chunk.text
            return
        except Exception as e:
            last_error = e
            if started:  # reply already partly shown; don't restart it
                yield "\n\n(The reply was cut off. Please ask again.)"
                return
            code = getattr(e, "code", None)
            if code in (400, 401, 403):  # a different model won't fix a bad key
                break
    yield "Sorry, I couldn't get a reply. " + _explain(last_error)


if __name__ == "__main__":
    print("MindPath AI (type 'quit' to exit)")
    print(DISCLAIMER)
    print("MindPath:", GREETING)
    history = []
    while True:
        user = input("You: ").strip()
        if user.lower() in {"quit", "exit"}:
            break
        if not user:
            continue
        history.append({"role": "user", "content": user})
        print("MindPath: ", end="", flush=True)
        reply = ""
        for chunk in stream_reply(history):
            print(chunk, end="", flush=True)
            reply += chunk
        print()
        history.append({"role": "assistant", "content": reply})
