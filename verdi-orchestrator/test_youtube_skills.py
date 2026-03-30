import os
import sys
from dotenv import load_dotenv

sys.path.append(os.path.join(os.path.dirname(__file__), "backend"))
load_dotenv(os.path.join(os.path.dirname(__file__), "backend", ".env"))

from backend.services.gemini_service import generate_script

def main():
    theme = "Como Usar Inteligência Artificial na Educação em 2026"
    products = ["video_aula", "youtube_metadata"]
    specialists = [
        {"name": "Prof. Sandeco", "role": "Especialista em IA Educacional"},
        {"name": "Copywriter SEO", "role": "Especialista em Ranqueamento e Conversão"}
    ]
    
    print("Testing generate_script with youtube_metadata...")
    output = generate_script(theme, products, 15, specialists)
    
    with open("test_output_youtube.md", "w", encoding="utf-8") as f:
        f.write(output or "Failed to generate")
        
    print("Test complete. Output written to test_output_youtube.md.")

if __name__ == "__main__":
    main()
