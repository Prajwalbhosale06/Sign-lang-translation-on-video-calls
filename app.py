from flask import Flask, request, jsonify, render_template
from flask_socketio import SocketIO, emit, join_room, leave_room
from flask_cors import CORS
import cv2
import pickle
import numpy as np
import base64
from cvzone.HandTrackingModule import HandDetector
import os
import io

# --- Translation Imports ---
from deep_translator import GoogleTranslator
from gtts import gTTS

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret!'
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# --- 1. Load Model ---
print("Loading sign language model...")
try:
    with open('model.p', 'rb') as f:
        model = pickle.load(f)
    print("Model loaded successfully!")
except FileNotFoundError:
    print("Error: model.p not found. Sign detection will not work, but video/chat will.")
    model = None

# --- 2. Initialize Hand Detector ---
detector = HandDetector(maxHands=2, detectionCon=0.8)

# --- 3. Helper Functions ---
def get_normalized_landmarks(hand):
    lmList = hand['lmList']
    x, y, w, h = hand['bbox']
    normalized = []
    for lm in lmList:
        norm_x = (lm[0] - x) / w
        norm_y = (lm[1] - y) / h
        normalized.extend([norm_x, norm_y])
    return normalized

def process_frame_for_sign_detection(frame_data):
    if model is None:
        return None
    try:
        if ',' in frame_data:
            frame_data = frame_data.split(',')[1]
            
        img_bytes = base64.b64decode(frame_data)
        nparr = np.frombuffer(img_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is None:
            return None

        hands, img = detector.findHands(img, draw=False)
        
        if hands:
            data_aux = []
            hand1 = hands[0]
            data_aux.extend(get_normalized_landmarks(hand1))
            
            if len(hands) == 2:
                hand2 = hands[1]
                data_aux.extend(get_normalized_landmarks(hand2))
            else:
                data_aux.extend([0] * 42) 
            
            prediction = model.predict([data_aux])
            probabilities = model.predict_proba([data_aux])
            confidence = np.max(probabilities)
            
            if confidence > 0.7:
                return {
                    'sign': prediction[0],
                    'confidence': float(confidence),
                    'hands_detected': len(hands)
                }
        return None
    except Exception as e:
        return None

# --- 4. Routes ---
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/health')
def health():
    return jsonify({"status": "healthy", "model_loaded": model is not None})

@app.route('/get-languages')
def get_languages():
    languages = {
        "afrikaans": "af", "albanian": "sq", "amharic": "am", "arabic": "ar",
        "armenian": "hy", "azerbaijani": "az", "basque": "eu", "belarusian": "be",
        "bengali": "bn", "bosnian": "bs", "bulgarian": "bg", "catalan": "ca",
        "cebuano": "ceb", "chichewa": "ny", "chinese (simplified)": "zh-CN",
        "chinese (traditional)": "zh-TW", "corsican": "co", "croatian": "hr",
        "czech": "cs", "danish": "da", "dutch": "nl", "english": "en",
        "esperanto": "eo", "estonian": "et", "filipino": "tl", "finnish": "fi",
        "french": "fr", "frisian": "fy", "galician": "gl", "georgian": "ka",
        "german": "de", "greek": "el", "gujarati": "gu", "haitian creole": "ht",
        "hausa": "ha", "hawaiian": "haw", "hebrew": "iw", "hindi": "hi",
        "hmong": "hmn", "hungarian": "hu", "icelandic": "is", "igbo": "ig",
        "indonesian": "id", "irish": "ga", "italian": "it", "japanese": "ja",
        "javanese": "jw", "kannada": "kn", "kazakh": "kk", "khmer": "km",
        "korean": "ko", "kurdish (kurmanji)": "ku", "kyrgyz": "ky", "lao": "lo",
        "latin": "la", "latvian": "lv", "lithuanian": "lt", "luxembourgish": "lb",
        "macedonian": "mk", "malagasy": "mg", "malay": "ms", "malayalam": "ml",
        "maltese": "mt", "maori": "mi", "marathi": "mr", "mongolian": "mn",
        "myanmar (burmese)": "my", "nepali": "ne", "norwegian": "no", "pashto": "ps",
        "persian": "fa", "polish": "pl", "portuguese": "pt", "punjabi": "pa",
        "romanian": "ro", "russian": "ru", "samoan": "sm", "scots gaelic": "gd",
        "serbian": "sr", "sesotho": "st", "shona": "sn", "sindhi": "sd",
        "sinhala": "si", "slovak": "sk", "slovenian": "sl", "somali": "so",
        "spanish": "es", "sundanese": "su", "swahili": "sw", "swedish": "sv",
        "tajik": "tg", "tamil": "ta", "telugu": "te", "thai": "th", "turkish": "tr",
        "ukrainian": "uk", "urdu": "ur", "uzbek": "uz", "vietnamese": "vi",
        "welsh": "cy", "xhosa": "xh", "yiddish": "yi", "yoruba": "yo", "zulu": "zu"
    }
    return jsonify(languages)

@app.route('/translate-audio', methods=['POST'])
def translate_audio():
    try:
        data = request.json
        text = data.get("text")
        target_lang = data.get("language", "en") 

        if not text:
            return jsonify({"error": "No text received"}), 400

        print(f"Translating '{text}' to '{target_lang}'...") 

        # 1. Translate
        translated_text = GoogleTranslator(source='auto', target=target_lang).translate(text)
        
        # 2. Text-to-Speech
        tts = gTTS(text=translated_text, lang=target_lang, slow=False)
        audio_bytes = io.BytesIO()
        tts.write_to_fp(audio_bytes)
        audio_bytes.seek(0)

        # 3. Base64 encode
        audio_b64 = base64.b64encode(audio_bytes.read()).decode("utf-8")
        audio_data_url = f"data:audio/mp3;base64,{audio_b64}"

        return jsonify({
            "translated_text": translated_text,
            "audio_base64": audio_data_url
        })
    except Exception as e:
        print("Translation error:", e)
        return jsonify({"error": str(e)}), 500


# --- 5. Socket Events ---
rooms = {}

@socketio.on('connect')
def handle_connect():
    print(f'Client connected: {request.sid}')
    emit('connected', {'sid': request.sid})

@socketio.on('disconnect')
def handle_disconnect():
    print(f'Client disconnected: {request.sid}')
    for room_id in list(rooms.keys()):
        if request.sid in rooms[room_id]:
            rooms[room_id].remove(request.sid)
            emit('user-disconnected', {'userId': request.sid}, room=room_id)
            if len(rooms[room_id]) == 0:
                del rooms[room_id]

@socketio.on('join-room')
def handle_join_room(data):
    room_id = data.get('roomId')
    user_name = data.get('userName', 'Anonymous')
    
    if not room_id:
        return
    
    join_room(room_id)
    
    if room_id not in rooms:
        rooms[room_id] = []
    
    rooms[room_id].append(request.sid)
    print(f'User {user_name} ({request.sid}) joined room {room_id}')
    
    emit('user-joined', {
        'userId': request.sid,
        'userName': user_name,
        'roomUsers': rooms[room_id]
    }, room=room_id, include_self=False)

@socketio.on('process-frame')
def handle_process_frame(data):
    frame_data = data.get('frame')
    room_id = data.get('roomId')
    user_name = data.get('userName', 'Anonymous')
    
    if not frame_data or not room_id:
        return
        
    result = process_frame_for_sign_detection(frame_data)
    
    if result:
        emit('sign-detected', {
            'userId': request.sid,
            'userName': user_name,
            'sign': result['sign'],
            'confidence': result['confidence'],
            'timestamp': data.get('timestamp')
        }, room=room_id)

# --- NEW: Speech Handling ---
@socketio.on('send-speech')
def handle_send_speech(data):
    room_id = data.get('roomId')
    if room_id:
        # Broadcasting speech text to everyone in the room (including sender if needed, but usually sender sees their own)
        emit('speech-detected', {
            'userId': request.sid,
            'userName': data.get('userName', 'Anonymous'),
            'text': data.get('text'),
            'timestamp': data.get('timestamp')
        }, room=room_id)

@socketio.on('send-message')
def handle_send_message(data):
    room_id = data.get('roomId')
    message = data.get('message')
    user_name = data.get('userName', 'Anonymous')
    
    if room_id and message:
        emit('receive-message', {
            'userId': request.sid,
            'userName': user_name,
            'message': message,
            'timestamp': data.get('timestamp')
        }, room=room_id)

@socketio.on('webrtc-offer')
def handle_offer(data):
    emit('webrtc-offer', {'offer': data.get('offer'), 'senderId': request.sid}, room=data.get('targetId'))

@socketio.on('webrtc-answer')
def handle_answer(data):
    emit('webrtc-answer', {'answer': data.get('answer'), 'senderId': request.sid}, room=data.get('targetId'))

@socketio.on('webrtc-ice-candidate')
def handle_ice_candidate(data):
    emit('webrtc-ice-candidate', {'candidate': data.get('candidate'), 'senderId': request.sid}, room=data.get('targetId'))

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5001))
    print(f"Starting server on port {port}...")
    socketio.run(app, host='0.0.0.0', port=port, debug=True)