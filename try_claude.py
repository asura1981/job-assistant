import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()

message = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=200,
    messages=[{"role": "user", "content": "用一句話說明什麼是 Pydantic"}],
)
for block in message.content:
    if block.type == "text":
        print(block.text)