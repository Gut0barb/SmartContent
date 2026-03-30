import requests
import os
from dotenv import load_dotenv
import json

load_dotenv()
HEYGEN_API_KEY = os.getenv("HEYGEN_API_KEY")
AVATAR_ID = os.getenv("AVATAR_ID")
VOICE_ID = os.getenv("VOICE_ID")

print(f"KEY: {HEYGEN_API_KEY[:4]}... AVATAR: {AVATAR_ID} VOICE: {VOICE_ID}")

url = "https://api.heygen.com/v2/video/generate"
payload = {
    "video_inputs": [
        {
            "character": {"type": "avatar", "avatar_id": AVATAR_ID, "avatar_style": "normal"},
            "voice": {"type": "text", "input_text": "Test script for generation", "voice_id": VOICE_ID, "speed": 1.0}
        }
    ],
    "test": True
}

headers = {"X-Api-Key": HEYGEN_API_KEY, "Content-Type": "application/json"}
res = requests.post(url, json=payload, headers=headers)
print("STATUS:", res.status_code)
print("BODY:", res.text)
