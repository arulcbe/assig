## Environment Setup & LangSmith Tracing

This project uses `gpt-4o-mini` via LangChain and logs execution traces to **LangSmith** (AWS US region).

### 1. Configure `.env`
Create a `.env` file in the project root with the following variables:

```env
OPENAI_API_KEY=<your_openai_api_key>

LANGSMITH_TRACING=true
LANGSMITH_ENDPOINT=[https://aws.api.smith.langchain.com](https://aws.api.smith.langchain.com)
LANGSMITH_API_KEY=<your_langsmith_api_key>
LANGSMITH_AGENT_ID=arul-traced-app
LANGSMITH_AGENT_ENVIRONMENT=local
LANGSMITH_PROJECT="caie-week2"
