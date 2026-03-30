import os
from dotenv import load_dotenv
from google import genai
import json

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

try:
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents="Responda: oi longo",
    )
    print("SUCCESS!")
    print(f"Text is: {repr(response.text)}")
    if hasattr(response, 'candidates') and response.candidates:
        print("Candidates block:")
        for i, c in enumerate(response.candidates):
            print(f"Candidate {i}: Finish Reason: {c.finish_reason}")
            if hasattr(c, 'safety_ratings'):
                print("Safety:", c.safety_ratings)
    print("Full structure:")
    print(response)
except Exception as e:
    print(f"ERROR calling Gemini: {type(e).__name__}: {e}")
