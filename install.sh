#!/bin/bash

echo "🚀 מתקין Smart AI..."

# בדיקת Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 לא מותקן. התקן מ-https://python.org"
    exit 1
fi

# התקנת ספריות
pip3 install groq ddgs flask -q

# יצירת תיקייה
mkdir -p ~/.smart-ai
cd ~/.smart-ai

# הורדת הקבצים
curl -s https://raw.githubusercontent.com/yonatandascalu12-cyber/smart-ai/main/app.py -o app.py
curl -s https://raw.githubusercontent.com/yonatandascalu12-cyber/smart-ai/main/static/index.html -o static/index.html
mkdir -p static

# הגדרת API key
echo ""
read -p "הכנס את ה-Groq API Key שלך: " api_key
echo "export GROQ_API_KEY=\"$api_key\"" >> ~/.zshrc
export GROQ_API_KEY="$api_key"

# פקודת ai
echo 'alias ai="python3 ~/.smart-ai/app.py"' >> ~/.zshrc
source ~/.zshrc 2>/dev/null

echo ""
echo "✅ Smart AI מותקן!"
echo "הרץ: ai"
