import os
from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse, HTMLResponse
from app.agent import PharmacyAgent
import json

# Create FastAPI application
app = FastAPI()

# Load environment variables from .env file
load_dotenv()

# Create the agent
# Get API key from environment variable
API_KEY = os.getenv("OPENAI_API_KEY")
print(f"🔑 API Key loaded: {API_KEY[:10]}..." if API_KEY else "❌ No API key found!")
if not API_KEY:
    raise ValueError("Missing OPENAI_API_KEY in .env file")

agent = PharmacyAgent(api_key=API_KEY)


@app.get("/", response_class=HTMLResponse)
async def home():
    """Returns the home page"""
    html_path = os.path.join(os.path.dirname(__file__), '..', 'frontend', 'index.html')
    with open(html_path, 'r', encoding='utf-8') as f:
        return f.read()


@app.post("/chat")
async def chat(request: Request):
    """Receives message from user and returns streaming response"""
    data = await request.json()
    user_message = data.get("message", "")

    async def generate():
        """Generator that returns response chunk by chunk"""
        for chunk in agent.chat(user_message):
            # Send each chunk as JSON
            yield f"data: {json.dumps({'content': chunk}, ensure_ascii=False)}\n\n"

        # End signal
        yield "data: [DONE]\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")


@app.post("/clear")
async def clear():
    """Clears conversation history"""
    agent.clear_history()
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)