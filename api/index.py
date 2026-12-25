from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
import requests
import os

load_dotenv()
api_key = os.getenv("OPENROUTER_API_KEY")

app = Flask(__name__)
CORS(app)

@app.route("/")
def home():
    return "Backend is running"

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user_message = data.get("message", "")

    # A new list for every request, so nothing is shared between users
    messages = [
        {"role": "system", "content": "You are a translator. Reply only with the translation."},
        {"role": "user", "content": user_message}
    ]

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

    result = response.json()

    if "choices" not in result:
        return jsonify({"error": result}), 500

    reply = result["choices"][0]["message"]["content"]
    return jsonify({"reply": reply})