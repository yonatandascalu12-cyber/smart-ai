import os
from flask import Flask, request, jsonify, send_from_directory
from groq import Groq
from ddgs import DDGS

import os as _os
app = Flask(__name__, static_folder=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "static"))
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

def search_web(query):
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=3))
            if not results:
                return ""
            texts = [f"- {r['title']}: {r['body']}" for r in results]
            return "\n".join(texts)
    except:
        return ""

@app.route("/")
def index():
    return send_from_directory(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "static"), "index.html")

@app.route("/chat", methods=["POST"])
def chat():
    data = request.json
    user = data.get("message", "")
    history = data.get("history", [])

    search_keywords = ["מה", "מי", "איפה", "מתי", "כמה", "למה", "איך", "חדשות", "היום", "עכשיו", "קרה", "?"]
    should_search = any(kw in user for kw in search_keywords)
    web_info = search_web(user) if should_search else ""

    if web_info:
        content = f"מידע עדכני מהאינטרנט:\n{web_info}\n\nשאלת המשתמש: {user}"
    else:
        content = user

    messages = [
        {"role": "system", "content": "אתה עוזר AI ישראלי. עונה תמיד בעברית בלבד. תשובות קצרות וברורות."}
    ] + history + [{"role": "user", "content": content}]

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages
    )

    answer = response.choices[0].message.content
    return jsonify({"answer": answer})

if __name__ == "__main__":
    app.run(debug=True)
