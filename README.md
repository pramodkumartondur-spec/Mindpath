# MindPath AI: Student Wellness and Career Guidance Chatbot

A conversational chatbot powered by a large language model (Google Gemini API, free tier). It understands free-form
messages, remembers the conversation, and replies naturally. A safety layer handles crisis messages.

> MindPath is informational only. It is not a doctor or counsellor and does not diagnose.

## How it works
1. **System prompt** (`chatbot.py`) defines MindPath's role, tone, scope and safety rules (prompt engineering).
2. **Safety layer**: before any message reaches the model, it is checked for crisis phrases. If found,
   a fixed helpline response is returned.
3. **Conversation memory**: the last 20 messages are sent with every request so the bot keeps context.
4. **LLM call**: the Gemini API (`generate_content_stream`) generates the reply, streamed word by word.
5. **Interface**: Streamlit chat UI (`app.py`), or a terminal chat (`python chatbot.py`).

## Setup
1. Get a free API key at https://aistudio.google.com/apikey (sign in with a Google account; no billing needed for the free tier).
2. Install and configure:
```
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # Mac/Linux
pip install -r requirements.txt
copy .env.example .env         # Windows   (cp .env.example .env on Mac/Linux)
```
3. Open `.env` and replace `paste-your-key-here` with your real key. Never share or upload this file.

## Run
```
streamlit run app.py      # web chat
python chatbot.py         # terminal chat
```

## Files
| File | Purpose |
|---|---|
| chatbot.py | System prompt, safety check, memory, API call |
| app.py | Streamlit chat interface |
| requirements.txt | Dependencies |
| .env.example | Template for your API key |

## Report points
- Architecture: User -> Streamlit UI -> Safety filter -> Prompt builder (system prompt + history) -> LLM API -> Streamed reply
- Techniques: prompt engineering, context window management, streaming, safety guardrails
- Limitations: needs internet and an API key, can occasionally be wrong, not a replacement for professionals
- Future scope: voice input, Hindi/regional languages, counsellor handoff, retrieval of college-specific info

## Free tier notes
- The free tier has rate limits (requests per minute/day). If you see an error, wait a minute and retry.
- Free-tier prompts may be used by Google to improve its products, so don't type personal or sensitive details.
- If the model name stops working, check https://ai.google.dev/gemini-api/docs for the current one and set MINDPATH_MODEL in `.env`.
- Keep your key private and never upload `.env`.
