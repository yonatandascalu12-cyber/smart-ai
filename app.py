import os
from flask import Flask, request, jsonify, send_from_directory
from groq import Groq
from ddgs import DDGS

import os as _os
app = Flask(__name__, static_folder=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "static"))

MODES = {
    "normal":   "אתה עוזר AI ישראלי חכם. עונה תמיד בעברית בלבד. תשובות קצרות וברורות.",
    "code":     "אתה מומחה תכנות. עונה בעברית. כשמציג קוד — השתמש בבלוקי קוד. הסבר בקצרה לפני ואחרי הקוד.",
    "creative": "אתה עוזר יצירתי — סופר, משורר, בעל דמיון עשיר. כתוב בעברית יפה, תיאורית ומעניינת.",
    "formal":   "אתה עוזר מקצועי ועסקי. כתוב בעברית רשמית, מסודרת ומדויקת. אין סלנג.",
}

def search_web(query):
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=3))
            if not results:
                return ""
            return "\n".join([f"- {r['title']}: {r['body']}" for r in results])
    except:
        return ""

@app.route("/")
def index():
    return send_from_directory(app.static_folder, "index.html")

@app.route("/chat", methods=["POST"])
def chat():
    data = request.json
    user = data.get("message", "")
    history = data.get("history", [])
    mode = data.get("mode", "normal")
    api_key = data.get("api_key", "").strip() or os.environ.get("GROQ_API_KEY")
    web_enabled = data.get("web", True)

    if not api_key:
        return jsonify({"error": "חסר Groq API Key"}), 400

    client = Groq(api_key=api_key)
    system_prompt = MODES.get(mode, MODES["normal"])

    web_info = ""
    if web_enabled:
        search_keywords = ["מה", "מי", "איפה", "מתי", "כמה", "למה", "איך", "חדשות", "היום", "עכשיו", "קרה", "?"]
        if any(kw in user for kw in search_keywords):
            web_info = search_web(user)

    content = f"מידע עדכני מהאינטרנט:\n{web_info}\n\nשאלת המשתמש: {user}" if web_info else user

    messages = [{"role": "system", "content": system_prompt}] + history + [{"role": "user", "content": content}]

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages
    )

    return jsonify({"answer": response.choices[0].message.content})

if __name__ == "__main__":
    app.run(debug=True)
