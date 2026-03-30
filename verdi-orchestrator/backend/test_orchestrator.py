import os
from dotenv import load_dotenv
load_dotenv()

from services.gemini_service import generate_script

def test_generation():
    theme = "Gestão de Resíduos Sólidos"
    products = ["video_aula", "artigos"]
    duration = 5
    specialists = [{"name": "Dr. Silva", "role": "Engenheiro Ambiental"}]
    
    print("Generating script...")
    result = generate_script(theme, products, duration, specialists)
    print("Generation complete!")
    print("="*40)
    print(result)
    print("="*40)
    
    if "[START_VIDEO_AULA]" in result and "[START_ARTIGO]" in result:
        print("SUCCESS! Both tags present.")
    else:
        print("FAILED! Tags missing.")

if __name__ == "__main__":
    test_generation()
