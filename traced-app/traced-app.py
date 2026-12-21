import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

# Load your OPENAI_API_KEY from a .env file (or set it in your environment)
load_dotenv()

# Ensure the API key is available
if not os.getenv("OPENAI_API_KEY"):
    raise ValueError("OPENAI_API_KEY not found. Set it as an environment variable or in a .env file.")

# Initialize the model
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)

# Define your list of prompts
prompts = [
    "Explain the difference between a list and a tuple in Python in one sentence.",
    "Give me 3 catchy names for a coffee shop.",
    "Translate 'Good morning, how are you?' into Spanish."
]

# Loop through the prompts and print the responses
for i, p in enumerate(prompts, start=1):
    print(f"--- Prompt {i}: {p} ---")
    try:
        response = llm.invoke(p)
        print(response.content)
    except Exception as e:
        print(f"Error processing prompt {i}: {e}")
    print()
