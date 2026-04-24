# Sign Language Detection on Video Calls

A real-time communication project that combines:
- Video calling and chat
- Live sign language detection from webcam frames
- Optional text translation + text-to-speech output

The repository contains multiple experiments and prototypes. The main runnable implementation is the Flask + Socket.IO app in the project root (`app.py`).

## Features

- Real-time room-based video call signaling via Socket.IO
- Sign detection from incoming video frames using a trained model (`model.p`)
- Chat messaging in call rooms
- Speech text relay events
- Translation endpoint with generated audio output

## Tech Stack

- Backend: Python, Flask, Flask-SocketIO
- CV/ML: OpenCV, NumPy, cvzone, scikit-learn model via pickle
- Translation/TTS: deep-translator, gTTS
- Supporting prototype APIs: Node.js + Express + MySQL

## Project Structure

- `app.py`: Main Flask + Socket.IO server with sign detection pipeline
- `templates/index.html`: Main frontend template served by Flask
- `run.py`: Local webcam sign detection runner
- `train.py`, `test.py`: Training/testing scripts for the sign model
- `model.p`: Trained sign language model
- `final project/fast-api-final/`: Older/alternate prototype implementation
- `server.js`, `login.html`, `register_form.html`: Separate login API prototype (Node + MySQL)

## Prerequisites

- Python 3.9+
- pip
- Node.js 18+ (only needed for Node prototype folders)
- A webcam for local sign detection

## Setup (Main Flask App)

1. Create and activate a Python virtual environment.
2. Install dependencies:

```bash
pip install flask flask-socketio flask-cors opencv-python numpy cvzone deep-translator gTTS scikit-learn
```

3. Ensure `model.p` exists in the project root.

4. Run the server:

```bash
python app.py
```

5. Open the app in browser:

```text
http://127.0.0.1:5000
```

## Health Check

```text
GET /health
```

Returns server status and whether the ML model loaded successfully.

## Notes

- If `model.p` is missing, the app still starts but sign detection is disabled.
- This repo includes multiple archived/experimental files. Keep only production-ready modules if you plan to deploy.

## Future Improvements

- Add a pinned `requirements.txt`
- Move prototypes into dedicated folders with separate READMEs
- Add automated tests for Socket.IO events and detection pipeline
- Add Docker support for consistent local setup

## License

This project currently has no explicit license. Add a `LICENSE` file if you plan to share or distribute it publicly.
