# 📊 Sales Dashboard with an AI Sales Analyst
 
An interactive sales dashboard built with **Streamlit**, with a built-in chatbot,
**SalesBot**, that answers plain-English questions about the data on screen using
an OpenAI language model.
 
![App screenshot](docs/screenshot.png)
 
## Features
 
- **Interactive dashboard**: filter by region and time window, with KPI cards, a revenue trend line and a regional comparison chart
- **AI analyst chatbot**: ask questions like *"Which region sold the most?"* or *"How did laptop sales change from 2022 to 2025?"*
- **Grounded answers**: the bot receives the dashboard's data in its system prompt and is told to answer only from it, which reduces made-up numbers
- **Conversation memory**: chat history is stored in `st.session_state`, so follow-up questions work
- **Streaming replies**: responses appear word by word, like ChatGPT
- **Cost control**: a sliding window sends only the most recent 20 messages (in Lab 2, this technique cut prompt tokens by 77%)
- **Guardrails**: the system prompt keeps SalesBot on topic and resists prompt-injection attempts
- **Clear chat**: a sidebar button resets the conversation
- **Secure key handling**: the API key is loaded from `.env` or Streamlit secrets and never stored in the code
## Tech stack
 
| Layer | Tools |
|---|---|
| UI | Streamlit (`st.chat_input`, `st.chat_message`, `st.write_stream`) |
| Data | pandas, NumPy |
| LLM | OpenAI API (`gpt-4o-mini`) |
| Config | python-dotenv |
 
## How it works
 
```
User question ──► st.session_state.messages (full history)
                         │
                         ▼
   system prompt (role + rules + current data as CSV)
   + last 20 messages ──► OpenAI Chat Completions API
                         │
                         ▼
   streamed reply ──► shown in chat ──► appended to history
```
 
LLM APIs are stateless: every request starts from zero. The app keeps the
conversation itself and resends it each turn, along with a fresh snapshot of
the dashboard's data.
 
## Run it locally
 
**Requirements:** Python 3.10 or newer and an OpenAI API key.
 
```bash
# 1. Clone the repo
git clone https://github.com/daggimd/Sales-Dashboard-Chatbot.git
cd Sales-Dashboard-Chatbot
 
# 2. Create a virtual environment and install dependencies
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
 
# 3. Add your API key
cp .env.sample .env              # then open .env and paste your key after OPENAI_API_KEY=
 
# 4. Launch
python -m streamlit run app.py
```
 
The app opens at http://localhost:8501.
 
## Project structure
 
```
├── app.py             # Dashboard + chatbot
├── requirements.txt   # Python dependencies
├── .env.sample        # Template for your API key (copy to .env)
├── .gitignore         # Keeps .env and caches out of git
├── docs/
│   └── screenshot.png
└── labs/              # Course labs, each with code + notes.md
    ├── lab-01-first-api-call/
    ├── lab-02-memory/
    ├── lab-03-persona-bot/
    ├── lab-04-pizza-bot/
    ├── lab-05-reasoning-agent/
    └── lab-06-voice-bot/
```
 
## Course labs
 
Each lab folder holds my code changes and a `notes.md` with results, screenshots
and reflections.
 
| Lab | Topic | Highlight |
|---|---|---|
| [1](labs/lab-01-first-api-call/notes.md) | First API call | Structured system prompt; memory vs. no memory; temperature experiment |
| [2](labs/lab-02-memory/notes.md) | Memory | Sliding-window `trim_history()`: **77% fewer prompt tokens** at turn 10 |
| [3](labs/lab-03-persona-bot/notes.md) | Persona bot | Hardened prompt: prompt injection went from broken to blocked |
| [4](labs/lab-04-pizza-bot/notes.md) | PizzaBot | LLM slot extraction (temperature 0, JSON mode) + `validate()`; the LLM understood 5 of 5 slots in a casual sentence vs. 1 of 5 for regex |
| [5](labs/lab-05-reasoning-agent/notes.md) | Reasoning agent | Added add/subtract/divide tools to a ReAct loop; **82-test suite** including 10 property-based tests I wrote |
| [6](labs/lab-06-voice-bot/notes.md) | Voice bot | Timed speech-to-text, LLM and text-to-speech (average 6.1 s of silence; speech-to-text slowest); voice-friendly BloomBot |
 
## Notes
 
- The sales data is **simulated** with a fixed random seed, so the numbers are the same on every run.
- Built as the final project for STAT 5350, using the course's
  [chatbot labs](https://github.com/iportilla/5350-chatbot).
## What I learned
 
- **An LLM is stateless.** Memory, rules and cost control all live in my code, not the model.
- **The LLM understands; my code decides.** Extraction, tool calls and order completion are validated in Python.
- **Prompts guide, code guarantees.** I caught SalesBot miscalculating totals and fixed it by doing the math in Python.
- **Measure, don't guess.** Token usage, test counts and latency were all measured, not estimated.
## Possible next steps
 
- Connect to a real data source (CSV upload or a database)
- Let SalesBot call Python tools (as in Lab 5) for any calculation, not just pre-computed totals
- Add voice input to SalesBot using the Lab 6 pipeline
- Deploy to Streamlit Community Cloud for a live demo link
 