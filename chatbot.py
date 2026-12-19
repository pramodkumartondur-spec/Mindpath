"""MindPath AI (Gemini): LLM-powered chatbot for student wellness and career guidance."""
import os
import re
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

ENV_PATH = Path(__file__).resolve().parent / ".env"
load_dotenv(ENV_PATH)

MODEL = os.getenv("MINDPATH_MODEL", "gemini-3.8-flash")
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


def stream_reply(history):
    """Yield the assistant's reply in chunks. `history` ends with the user's latest message."""
    latest = history[-1]["content"]
    if is_crisis(latest):
        yield CRISIS_RESPONSE
        return
    try:
        contents = [
            types.Content(
                role="user" if m["role"] == "user" else "model",
                parts=[types.Part(text=m["content"])],
            )
            for m in _api_messages(history)
        ]
        config = types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT)
        for chunk in get_client().models.generate_content_stream(
            model=MODEL, contents=contents, config=config
        ):
            if chunk.text:
                yield chunk.text
    except RuntimeError as e:  # missing API key
        yield str(e)
    except Exception as e:  # network, quota, bad key, etc.
        yield f"Sorry, I couldn't reach the AI service right now ({type(e).__name__}). Please try again."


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