
import asyncio
import os

from openai import AsyncOpenAI
from agents import (
    Agent,
    Runner,
    OpenAIChatCompletionsModel,
    set_tracing_disabled,
)

from pathlib import Path
from dotenv import load_dotenv

# Ambil lokasi root project
BASE_DIR = Path(__file__).resolve().parent.parent

# Load file .env dari root project
ENV_PATH = BASE_DIR / ".env"
load_dotenv(dotenv_path=ENV_PATH)

# Konfigurasi AgentRouter
API_KEY = os.getenv("AGENT_ROUTER_TOKEN")
BASE_URL = "https://agentrouter.org/v1"
MODEL = "gpt-5"

# Debug konfigurasi (tanpa menampilkan API key)
print(f"ENV path: {ENV_PATH}")
print(f"ENV exists: {ENV_PATH.exists()}")
print(f"API key loaded: {bool(API_KEY)}")

if not API_KEY:
    raise ValueError("AGENT_ROUTER_TOKEN belum diatur")


# 2. Nonaktifkan tracing OpenAI
set_tracing_disabled(True)

# 3. Inisialisasi client
client = AsyncOpenAI(
    api_key=API_KEY,
    base_url=BASE_URL,
    timeout=30.0,
)

# 4. Buat agent sederhana
agent = Agent(
    name="Test Agent",
    instructions="You are a helpful AI assistant.",
    model=OpenAIChatCompletionsModel(
        model=MODEL,
        openai_client=client,
    ),
)


async def main():
    print("Testing AgentRouter connection...")

    try:
        result = await Runner.run(
        agent,
        "Reply with exactly OK."
        )

        print("SUCCESS!")
        print("Response:", result.final_output)

    except Exception as error:
        print("FAILED!")
        print(f"Error: {type(error).__name__}: {error}")


if __name__ == "__main__":
    asyncio.run(main())
