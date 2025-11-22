# Answertify

An AI-powered data analysis assistant that uses Python code interpretation to answer questions about your data.

## Prerequisites

- Python 3.11+
- [uv](https://github.com/astral-sh/uv) (recommended for dependency management)
- API Keys for:
  - [Groq](https://console.groq.com/)
  - [E2B](https://e2b.dev/) (for code sandboxing)

## Setup

1.  **Install dependencies**

    ```bash
    uv sync
    ```

2.  **Environment Configuration**

    Create a `.env` file in the root directory:

    ```bash
    touch .env
    ```

    Add your API keys:

    ```env
    GROQ_API_KEY=your_groq_api_key_here
    E2B_API_KEY=your_e2b_api_key_here
    # TAVILY_API_KEY=your_tavily_api_key_here  # Optional, if using search features
    ```

## Running the App

Start the Streamlit interface:

```bash
uv run streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`.

## Project Structure

- `app.py`: Streamlit frontend interface.
- `agent.py`: Backend logic for the AI agent and E2B sandbox integration.
- `data.csv` & `campaigns.csv`: Sample datasets loaded into the sandbox.

