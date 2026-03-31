import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv(override=True)
api_key = os.environ.get('GOOGLE_API_KEY')
print("Key length:", len(api_key) if api_key else 0)

genai.configure(api_key=api_key)

try:
    valid = [m.name for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
    with open('valid_models.txt', 'w') as f:
        f.write('\\n'.join(valid))
except Exception as e:
    print('ERROR:', str(e))
