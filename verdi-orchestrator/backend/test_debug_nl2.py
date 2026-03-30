import os
import requests
import urllib.parse
from dotenv import load_dotenv

load_dotenv()

theme = "Aula sobre bioremediacao"

url1 = f"https://image.pollinations.ai/prompt/{urllib.parse.quote(theme)}?width=1200&height=400&nologo=true"
url2 = f"https://pollinations.ai/p/{urllib.parse.quote(theme)}?width=1200&height=400"

print(f"Testing URL1: {url1}")
print("Status:", requests.get(url1, verify=False).status_code)

try:
    from services.notebooklm_service import generate_notebooklm_artifacts
    html = generate_notebooklm_artifacts(theme, "Conteúdo longo explicativo sobre bioremediação...")

    print("HTML GERADO (snippet):")
    print(html[html.find('<div class="grid">'):html.find('</body>')])
except Exception as e:
    print(f"FAILED TO IMPORT OR RUN: {e}")
