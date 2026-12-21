import os
import sys
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# Verify API key is set in the environment
if not os.getenv("OPENAI_API_KEY"):
    print("Error: OPENAI_API_KEY environment variable is not set.")
    sys.exit(1)

# 1. Prompt: Pin the exact format
prompt = ChatPromptTemplate.from_template(
    "Give me exactly 5 healthy breakfast ideas. "
    "Format them as a numbered list (1. to 5.), one line each. "
    "Do not include any preamble, introduction, or closing text."
)

# 2. Model: Use LangChain's ChatOpenAI
# (Default temperature is 0.7; set temperature=0 for more consistent outputs)
model = ChatOpenAI(model="gpt-4o-mini")

# 3. Output Parser: Extracts only the plain text string, not the AIMessage object
output_parser = StrOutputParser()

# Build and run the chain
chain = prompt | model | output_parser
response = chain.invoke({})

print(response)
