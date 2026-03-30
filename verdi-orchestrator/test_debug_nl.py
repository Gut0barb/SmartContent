import os
import requests
import sys
from dotenv import load_dotenv

# Try to load env in case running standalone
load_dotenv()

# We need to test pollinations
def test_pollinations(theme):
    import urllib.parse
    theme_encoded = urllib.parse.quote(f"A highly detailed, cinematic corporate or scientific diagram background visualizing {theme}, elegant, blue and green tones, bright, soft lighting")
    url = f"https://image.pollinations.ai/prompt/{theme_encoded}?width=1200&height=400&nologo=true"
    print(f"Testing Pollinations URL: {url}")
    try:
        r = requests.get(url, timeout=10)
        print(f"Pollinations Status: {r.status_code}")
        print(f"Content Type: {r.headers.get('Content-Type')}")
    except Exception as e:
        print(f"Pollinations Error: {e}")

# We need to test the gemini service directly
from backend.services.notebooklm_service import generate_notebooklm_artifacts

def test_gemini():
    theme = "Aula sobre bioremediacao"
    content = "A biorremediação é um processo que utiliza microorganismos vivos, como bacterias e fungos, para reduzir ou remover as concentrações de poluentes e compostos tóxicos do meio ambiente, como no solo e na água."
    
    print("Testing generate_notebooklm_artifacts...")
    html = generate_notebooklm_artifacts(theme, content)
    
    print("----- GENERATED HTML SNIPPET -----")
    print(html[html.find('<div class="grid">'):html.find('</body>')])
    print("----------------------------------")

if __name__ == "__main__":
    test_pollinations("Aula sobre bioremediacao")
    test_gemini()
