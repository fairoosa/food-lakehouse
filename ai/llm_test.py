
import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types


#1. Load your existing .env file
PROJECT_ROOT = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_ROOT / ".env")

#2. Read API key
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env")

# Create Gemini client
client = genai.Client(api_key=api_key)
print("client :", client)

# 4. Define system instruction
system_prompt = """
You are an experienced Data Engineering expert.
Explain technical concepts using simple English.
Give practical examples related to Databricks,
PySpark and Delta Lake.
"""

# 5. Send request to Gemini
response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="Explain Delta Lake in 3 line.",
    config = types.GenerateContentConfig(
        system_instruction=system_prompt,
        temperature=1,
    )
)

print(response.text)
