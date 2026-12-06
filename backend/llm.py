import os
import time

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

from backend.db import database as db

MODEL_BIG = os.getenv("GROQ_MODEL_BIG", "llama-3.3-70b-versatile")
MODEL_SMALL = os.getenv("GROQ_MODEL_SMALL", "llama-3.1-8b-instant")
# USD per 1M tokens (input, output). Check Groq's pricing page and update.
PRICE = {"openai/gpt-oss-120b": (0.15, 0.60), "openai/gpt-oss-20b": (0.075, 0.30)}
_client = None


def client():
    global _client
    if _client is None:
        from groq import Groq
        key = os.environ.get("GROQ_API_KEY")
        if not key:
            raise RuntimeError("GROQ_API_KEY is not set in .env")
        _client = Groq(api_key=key)
    return _client


def chat(messages, run_id=None, model=None, json_mode=False, retries=3, temperature=0.0):
    model = model or MODEL_BIG
    last = None
    for attempt in range(1, retries + 1):
        t0 = time.time()
        try:
            kw = {"response_format": {"type": "json_object"}} if json_mode else {}
            r = client().chat.completions.create(
                model=model, messages=messages, temperature=temperature, **kw)
            u = r.usage
            pin, pout = PRICE.get(model, (0.0, 0.0))
            cost = (u.prompt_tokens * pin + u.completion_tokens * pout) / 1e6
            db.execute(
                "INSERT INTO llm_calls(run_id, model, prompt_tokens, completion_tokens, "
                "latency_ms, cost_usd, retries) VALUES (?,?,?,?,?,?,?)",
                (run_id, model, u.prompt_tokens, u.completion_tokens,
                 int((time.time() - t0) * 1000), cost, attempt - 1))
            return r.choices[0].message.content
        except Exception as e:
            last = e
            m = str(e).lower()
            if "404" in m or "model_not_found" in m or "tokens per day" in m:
                break
            db.execute(
                "INSERT INTO llm_calls(run_id, model, latency_ms, retries, error) VALUES (?,?,?,?,?)",
                (run_id, model, int((time.time() - t0) * 1000), attempt, str(e)[:500]))
            time.sleep(2 * attempt)
    raise RuntimeError("LLM failed after %d attempts: %s" % (retries, last))
