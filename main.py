"""import os
from dotenv import load_dotenv
from groq import Groq

# load .env into environment
load_dotenv(override=True)

# read key
api_key = os.getenv("GROQ_API_KEY")
assert api_key, "GROQ_API_KEY not found in environment"

# create client
client = Groq(api_key=api_key)
response = client.chat.completions.create(
    model="llama-3.1-8b-instant",
    messages=[
        {"role": "user", "content": "Reply with exactly: GROQ WORKS"}
    ]
)
"""


