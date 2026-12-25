from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
import requests
import os

load_dotenv()
api_key = os.getenv("OPENROUTER_API_KEY")

app = Flask(__name__)
CORS(app)

# NOTE: This global list does NOT work well on serverless.
# For production you should send the full conversation from the frontend.
conversation = [
    {
        "role": "system",
        "content": "You are a helpful customer support assistant. Be friendly, concise, and professional. Greet users warmly and help them with their questions."
    }
]

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user_message = data.get("message", "")

    # Better approach for serverless:
    # Let the frontend send the whole conversation history
    messages = data.get("messages")   # optional – if frontend sends history
    if not messages:
        # fallback to old global list (not reliable on Vercel)
        conversation.append({"role": "user", "content": user_message})
        messages = conversation

    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        },
        json={
            "model": "openrouter/free",
            "messages": messages
        },
        timeout=25
    )

    data = response.json()

    if "choices" not in data:
        return jsonify({"error": data}), 500

    reply = data["choices"][0]["message"]["content"]

    # only append if using the global list
    if not data.get("messages"):
        conversation.append({"role": "assistant", "content": reply})

    return jsonify({"reply": reply})

# Vercel needs this
app = app