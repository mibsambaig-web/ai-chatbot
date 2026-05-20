from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
import requests
import os

load_dotenv()
api_key = os.getenv("OPENROUTER_API_KEY")

app = Flask(__name__)
CORS(app)

conversation = [
    {
        "role": "system",
        "content": "You are a helpful customer support assistant. Be friendly, concise, and professional. Greet users warmly and help them with their questions."
    }
]

@app.route("/chat", methods=["POST"])
def chat():
    user_message = request.json["message"]
    conversation.append({"role": "user", "content": user_message})

    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
        },
        json={
            "model": "openrouter/free",
            "messages": conversation
        }
    )

    data = response.json()
    reply = data["choices"][0]["message"]["content"]
    conversation.append({"role": "assistant", "content": reply})
    return jsonify({"reply": reply})

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))