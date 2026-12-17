# Secretary

Secretary is a personal assistant with a Gradio interface. Give it a task and
success criteria, follow its live to-do list, and review its results.

[Try Secretary on Hugging Face Spaces](https://huggingface.co/spaces/yyySoSerious/secretary)

## Requirements

- Python 3.12+, [uv](https://docs.astral.sh/uv/), and Node.js (`npx`)
- OpenAI and Serper API keys

## Run locally

1. Install dependencies:
   ```sh
   uv sync
   ```
2. Create a `.env` file in the project root:
   ```dotenv
   OPENAI_API_KEY=your_openai_key
   SERPER_API_KEY=your_serper_key
   ```
   For push notifications, also set `PUSHOVER_USER_KEY` and
   `PUSHOVER_TOKEN_KEY`. Never commit this file.
3. Start the app:
   ```sh
   uv run python src/secretary/app.py
   ```
   Open the local URL printed in the terminal. The first run may download the
   Playwright and filesystem MCP servers through `npx`.

The assistant may pause for approval or request help with a browser action.
Review the request, complete any required action, and select **Approve &
continue**.

The filesystem sandbox is shared between sessions, and the app does not set up
authentication. Run it only in a trusted environment.
