import os
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from groq import Groq # You will need to run: pip install groq

# --- 1. SETUP ---
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# --- 2. GROQ CLIENT ---
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

@app.post("/api/v1/chatbot")
def chatbot(ev_input: dict):
    if not os.getenv("GROQ_API_KEY"):
        raise HTTPException(status_code=503, detail="Groq API Key missing")
    
    try:
        # llama-3.3-70b-versatile is the best free-tier model on Groq right now
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": "You are an EV expert. Provide concise help on battery and range."
                },
                {
                    "role": "user",
                    "content": ev_input.get("message"),
                }
            ],
            model="llama-3.3-70b-versatile",
        )
        return {"reply": chat_completion.choices[0].message.content}
    except Exception as e:
        # Friendly error handling for rate limits
        if "429" in str(e):
            return {"reply": "I'm a bit busy! Please wait 10 seconds and try again."}
        raise HTTPException(status_code=500, detail=str(e))

# (Keep your existing /forecast and /auth routes here)