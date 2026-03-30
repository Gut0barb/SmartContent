import os
from dotenv import load_dotenv
from google import genai
import sys

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    sys.exit(1)

try:
    client = genai.Client(api_key=api_key)
    for m in client.models.list(config={"query": "flash"}): # newer SDK uses list() instead of list_models() ? Let's just catch exceptions.
        pass
except Exception as e:
    pass
# Just a safer bet for 'google-genai', if list doesn't work, we use raw requests to find out
