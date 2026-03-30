import os
import requests
import json
import re

def apply_phonetic_glossary(text: str) -> str:
    rules = {
        r'\báreas\b': 'áreas',
        r'\bGAC\b': 'Gác',
        r'\bVerdi\b': 'Verde',
        r'\bQGIS\b': 'Quê giz',
        r'\bDNAPL\b': 'dí-népou',
        r'\bHPAs\b': 'agá-peás',
        r'\bHPA\b': 'agá-peá',
        r'\bTCE\b': 'tecêé',
        r'\bPCE\b': 'pecêé',
        r'\bDCE\b': 'decê-é',
        r'\bBTEX\b': 'bê-téx',
        r'\bsite\b': 'saite',
        r'\bTati\b': 'Táti',
        r'\bManus\b': 'Manús',
        r'\bGemini\b': 'Geminái',
        r'\bDD-038\b': 'dê-dê zero trinta e oito'
    }
    for pattern, replacement in rules.items():
        text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)
    return text

def chunk_text(text: str, max_length: int = 1200) -> list[str]:
    paragraphs = text.split("\n")
    chunks = []
    current = ""
    for p in paragraphs:
        p = p.strip()
        if not p: continue
        if len(current) + len(p) < max_length:
            current += " " + p if current else p
        else:
            if current: chunks.append(current)
            current = p
    if current: chunks.append(current)
    return chunks

def generate_heygen_video(script: str, theme: str):
    HEYGEN_API_KEY = os.getenv("HEYGEN_API_KEY", "")
    AVATAR_ID = os.getenv("AVATAR_ID", "default_avatar_id")
    VOICE_ID = os.getenv("VOICE_ID", "default_voice_id")
    
    clean_script = script or "Olá, roteiro vazio."
    if "[START_VIDEO_AULA]" in clean_script and "[END_VIDEO_AULA]" in clean_script:
        clean_script = clean_script.split("[START_VIDEO_AULA]")[1].split("[END_VIDEO_AULA]")[0].strip()
    elif "[START_REELS]" in clean_script and "[END_REELS]" in clean_script:
        clean_script = clean_script.split("[START_REELS]")[1].split("[END_REELS]")[0].strip()
        
    clean_script = clean_script.replace("[", "(").replace("]", ")").replace("*", "").replace("#", "")
    clean_script = apply_phonetic_glossary(clean_script)
    script_chunks = chunk_text(clean_script)
    
    base_name = re.sub(r'[^a-zA-Z0-9]+', '_', theme.lower())[:20]
    results = []

    if not HEYGEN_API_KEY:
        print("[HeyGen] API Key ausente. MOCK gerado.")
        for idx, chunk in enumerate(script_chunks):
            results.append({"title": f"aula_{base_name}_cena{idx+1:02d}", "video_id": f"mock_{idx+1}"})
        return results

    url = "https://api.heygen.com/v2/video/generate"
    headers = {"X-Api-Key": HEYGEN_API_KEY, "Content-Type": "application/json"}
    
    for idx, chunk in enumerate(script_chunks):
        title = f"aula_{base_name}_cena{idx+1:02d}"
        payload = {
            "video_inputs": [
                {
                    "character": {"type": "avatar", "avatar_id": AVATAR_ID, "avatar_style": "normal"},
                    "voice": {"type": "text", "input_text": chunk, "voice_id": VOICE_ID, "speed": 1.0}
                }
            ],
            "title": title,
            "test": False
        }
        try:
            response = requests.post(url, json=payload, headers=headers)
            if response.status_code == 200:
                vid = response.json().get("data", {}).get("video_id")
                results.append({"title": title, "video_id": vid, "status": "processing"})
            else:
                results.append({"title": title, "error": response.text})
        except Exception as e:
            results.append({"title": title, "error": str(e)})
            
    return results
