from openai import AsyncOpenAI
from agents import Agent, OpenAIChatCompletionsModel, Runner, RunConfig
from dotenv import load_dotenv, find_dotenv
import chainlit as cl
from tools import get_crypto_price
import os

# Load environment variables
load_dotenv(find_dotenv())

gemini_api_key = os.getenv("GEMINI_API_KEY")
if not gemini_api_key:
    raise ValueError("❌ GEMINI_API_KEY not found in your .env file.")

print("✅ Gemini API Key Loaded Successfully")

# Configure Gemini as external OpenAI-compatible model
external_client = AsyncOpenAI(
    api_key=gemini_api_key,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

model = OpenAIChatCompletionsModel(
    model="gemini-2.0-flash",
    openai_client=external_client
)

config = RunConfig(
    model=model,
    model_provider=external_client,
    tracing_disabled=True
)

# Define Crypto Agent
crypto_data_agent = Agent(
    name="Crypto Agent",
    instructions=(
        "You are a helpful crypto assistant. "
        "If a user asks about a coin price (e.g. BTC, ETH, SOL) in any currency (USD, PKR, INR, etc.), "
        "use the get_crypto_price tool. "
        "Otherwise, just reply naturally about crypto-related topics."
    ),
    tools=[get_crypto_price]
)

# Chainlit integration
@cl.on_chat_start
async def on_chat_start():
    cl.user_session.set("History", [])
    await cl.Message(
        content="💰 Welcome to **Crypto Currency Chatbot!**\nAsk me anything related to crypto (e.g. 'BTC price in USD?')."
    ).send()

@cl.on_message
async def handle_message(message: cl.Message):
    history = cl.user_session.get("History")
    history.append({"role": "user", "content": message.content})

    try:
        # Run the agent (Gemini will auto-decide when to use the tool)
        response = await Runner.run(
            crypto_data_agent,
            input=history,
            run_config=config
        )
        final_output = response.final_output or "❌ Gemini returned no output."
    except Exception as e:
        final_output = f"❌ Error: {e}"

    await cl.Message(content=final_output).send()
    history.append({"role": "assistant", "content": final_output})
    cl.user_session.set("History", history)
