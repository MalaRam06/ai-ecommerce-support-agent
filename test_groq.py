from groq import Groq
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Connect to Groq
client = Groq()

# Send a test message
response = client.chat.completions.create(
    model="openai/gpt-oss-20b",
    messages=[
        {
            "role": "user",
            "content": "Hello! Introduce yourself as an e-commerce support assistant."
        }
    ]
)

# Print AI response
print(response.choices[0].message.content)