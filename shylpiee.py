from flask import Flask, render_template, request, jsonify
import nltk
import random
from nltk.sentiment import SentimentIntensityAnalyzer

app = Flask(__name__)

# Download NLTK resource if not already present
nltk.download('vader_lexicon')

# Initialize sentiment analyzer
sia = SentimentIntensityAnalyzer()
chat_memory = []

# Response mapping
responses = {
    "joy": ["That’s awesome! Tell me more! 🎉", "You seem happy! What’s the good news?", "I love hearing positive things! 😊"],
    "sadness": ["I'm here for you. Want to talk about it? 💙", "You’re not alone. I’m listening.", "I hope things get better for you."],
    "anger": ["I sense frustration. Want to vent? 😠", "It's okay to be angry. Let’s talk.", "What happened? I’m here to listen."],
    "fear": ["That sounds scary! 😨", "I understand why you'd feel that way.", "Do you want to talk about what’s worrying you?"],
    "surprise": ["Wow! That sounds unexpected! 😲", "Tell me more about it!", "That must have been surprising!"],
    "disgust": ["That doesn’t sound pleasant. Want to share more?", "I understand why you feel this way.", "That sounds frustrating!"],
    "love": ["That’s so sweet! ❤️", "Love is a wonderful thing! Tell me more.", "That sounds beautiful!"],
    "guilt": ["Feeling guilty is tough. Do you want to talk about it?", "We all make mistakes. What happened?", "I understand. It’s okay to forgive yourself."],
    "boredom": ["Feeling bored? Let’s chat! 😊", "Maybe try something new today!", "What’s something fun you like to do?"],
    "gratitude": ["That’s kind of you to say! 😊", "I appreciate your words!", "It means a lot, thank you!"],
    "question": ["That’s a great question! Let me think…", "Hmm, I’d love to answer that!", "Interesting! Let’s find out together!"],
    "greeting": ["Hello! How’s your day? 😊", "Hi there! What’s on your mind?", "Hey! Let’s chat!"],
    "goodbye": ["Goodbye! Take care! 😊", "See you later! Stay happy!", "I’ll miss our chats!"],
    "health": ["I’m sorry you’re feeling unwell. Take care! 💙", "Have you seen a doctor?", "I hope you feel better soon!"],
    "relationship": ["Breakups are tough. I’m here for you. 💙", "Losing someone you love is painful. Want to talk?", "Give yourself time to heal. You’re not alone."],
    "career": ["Congratulations on your job! 🎉", "Work can be stressful sometimes. Need advice?", "That’s amazing! Tell me more about your work!"],
    "neutral": ["I'm here to chat! What’s on your mind? 😊", "Tell me something interesting!", "I’m listening! Feel free to share."],
}

def detect_emotion(text):
    scores = sia.polarity_scores(text)
    compound = scores['compound']
    text_lower = text.lower()

    if any(word in text_lower for word in ["love", "crush", "relationship", "date"]):
        return "love"
    elif any(word in text_lower for word in ["die", "suicide", "kill myself"]):
        return "fear"
    elif any(word in text_lower for word in ["bored", "nothing to do"]):
        return "boredom"
    elif any(word in text_lower for word in ["promotion", "new job", "career"]):
        return "career"
    elif any(word in text_lower for word in ["sick", "ill", "not feeling well"]):
        return "health"
    elif any(word in text_lower for word in ["breakup", "lover left", "heartbroken"]):
        return "relationship"
    elif any(word in text_lower for word in ["thank you", "thanks", "grateful"]):
        return "gratitude"
    elif any(word in text_lower for word in ["hello", "hi", "hey", "good morning", "good evening"]):
        return "greeting"
    elif any(word in text_lower for word in ["bye", "goodbye", "see you later"]):
        return "goodbye"
    elif any(word in text_lower for word in ["?", "how", "what", "why", "who", "where"]):
        return "question"
    elif compound >= 0.5:
        return "joy"
    elif compound > 0.1:
        return "surprise"
    elif compound <= -0.5:
        return "anger"
    elif compound < -0.2:
        return "sadness"
    else:
        return "neutral"

def generate_response(emotion):
    global chat_memory
    if len(chat_memory) > 5:
        chat_memory.pop(0)
    chat_memory.append(emotion)

    if chat_memory.count("sadness") > 2:
        return "I noticed you’ve been feeling down. Want to talk about it?"
    elif chat_memory.count("anger") > 2:
        return "I see you've been frustrated. Maybe taking a short break would help?"
    elif chat_memory.count("joy") > 2:
        return "You're in such a great mood! What’s been making you happy? 😊"

    return random.choice(responses[emotion])

@app.route("/")
def home():
    return render_template("chat.html")

@app.route("/get_response", methods=["POST"])
def get_bot_response():
    user_input = request.form["message"]

    if user_input.strip().lower() == "exit":
        return jsonify({
            'response': "Goodbye! Take care! 😊",
            'emotion': 'goodbye',
            'exit': True
        })

    emotion = detect_emotion(user_input)
    response = generate_response(emotion)
    return jsonify({
        'response': response,
        'emotion': emotion,
        'exit': False
    })

if __name__ == "__main__":
    app.run(debug=True)
