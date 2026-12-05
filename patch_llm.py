p = "backend/llm.py"
s = open(p, encoding="utf-8").read()
s = s.replace(
    'PRICE = {MODEL_BIG: (0.59, 0.79), MODEL_SMALL: (0.05, 0.08)}',
    'PRICE = {"openai/gpt-oss-120b": (0.15, 0.60), "openai/gpt-oss-20b": (0.075, 0.30)}')
s = s.replace(
    "            last = e\n",
    "            last = e\n            if \"404\" in str(e) or \"model_not_found\" in str(e):\n                break\n", 1)
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched")