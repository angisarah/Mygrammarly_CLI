import httpx
import sys

# ── Config ────────────────────────────────────────────────────────────────────
OLLAMA_URL   = "http://localhost:11434"
OLLAMA_MODEL = "gemma4"   # change to match your exact `ollama list` name

SYSTEM_PROMPT = """You are a professional editor and language expert.
Your only job is to correct the text the user sends you.
Fix every grammar, vocabulary, punctuation, clarity, and communication issue.
Return ONLY the corrected paragraph — no explanations, no bullet points,
no labels like "Corrected:" or "Here is…".  Don't modify anything under "",Just the improved text.Check and correct Correct sentence structure (subject + verb + object, where needed) Proper verb tense Subject-verb agreement Correct use of articles (a, an, the),Proper punctuation,Correct word forms and spelling,Fluency,Coherenc,Consistency"""


# ── Ollama call ───────────────────────────────────────────────────────────────
def proofread(paragraph: str) -> str:
    payload = {
        "model": OLLAMA_MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user",   "content": paragraph},
        ],
        "stream": False,
    }
    with httpx.Client(timeout=180.0) as client:
        response = client.post(f"{OLLAMA_URL}/api/chat", json=payload)
        response.raise_for_status()
        return response.json()["message"]["content"].strip()


# ── CLI loop ──────────────────────────────────────────────────────────────────
def main():
    print("=" * 60)
    print("  Proofreader CLI  —  powered by Ollama /", OLLAMA_MODEL)
    print("  Type your paragraph and press Enter twice to submit.")
    print("  Commands:  :quit  :clear")
    print("=" * 60)

    while True:
        # Collect multi-line input (blank line = submit)
        print("\nYou ➜  ", end="", flush=True)
        lines = []
        try:
            while True:
                line = input()
                if line.strip() == "":
                    break
                if line.strip().lower() == ":quit":
                    print("Goodbye.")
                    sys.exit(0)
                if line.strip().lower() == ":clear":
                    lines = []
                    print("(cleared — start typing again)")
                    continue
                lines.append(line)
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            sys.exit(0)

        paragraph = " ".join(lines).strip()
        if not paragraph:
            continue

        print("\n✍️  Proofreading…", flush=True)

        try:
            corrected = proofread(paragraph)
            print("\n─── Corrected ──────────────────────────────────────────")
            print(corrected)
            print("────────────────────────────────────────────────────────")

        except httpx.ConnectError:
            print("❌  Cannot reach Ollama. Run:  ollama serve")
        except httpx.HTTPStatusError as exc:
            print(f"❌  Ollama error {exc.response.status_code}: {exc.response.text[:200]}")
        except Exception as exc:
            print(f"❌  Unexpected error: {exc}")


if __name__ == "__main__":
    main()
