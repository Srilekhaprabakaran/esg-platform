import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
key = os.getenv("GROQ_API_KEY")
if not key:
    print("ERROR: No GROQ_API_KEY in .env")
    raise SystemExit

client = Groq(api_key=key)

models = [m.id for m in client.models.list().data]
print("Models available:", models)

# skip speech, audio, guard and other non-chat models
skip = ["whisper", "guard", "tts", "orpheus", "playai", "safeguard", "embed"]
chat = [m for m in models if not any(s in m for s in skip)]

# try preferred models first, then the rest
preferred = ["llama-3.3-70b-versatile", "llama-3.1-8b-instant", "openai/gpt-oss-20b"]
order = [m for m in preferred if m in chat] + [m for m in chat if m not in preferred]

for model in order[:6]:
    print("Trying:", model)
    try:
        r = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": "Say: ESG platform ready"}],
        )
        print("WORKS:", model)
        print("Reply:", r.choices[0].message.content)
        print("Input tokens:", r.usage.prompt_tokens)
        print("Output tokens:", r.usage.completion_tokens)
        break
    except Exception as e:
        print("  Failed:", str(e)[:120])
else:
    print("No chat model worked.")