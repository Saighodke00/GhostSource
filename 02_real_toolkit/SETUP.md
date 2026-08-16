# BinLift — Real Setup Guide (100% free)

## 1. Install Ghidra (the decompiler)
- Download from: https://ghidra-sre.org (official NSA release, free)
- Needs Java 21 (JDK). Install with:
  - Ubuntu/Debian: `sudo apt install openjdk-21-jdk`
  - Mac: `brew install openjdk@21`
  - Windows: download JDK from adoptium.net
- Unzip Ghidra, no installer needed. Note the path, e.g. `~/ghidra_11.x`

## 2. Get a free Groq API key (no local model needed — good for older/lower-RAM laptops)
- Go to https://console.groq.com and sign up (free, no credit card)
- Click "API Keys" -> "Create API Key", copy it
- Set it in your terminal:
  ```
  export GROQ_API_KEY="paste_your_key_here"        # Mac/Linux
  setx GROQ_API_KEY "paste_your_key_here"           # Windows (open new terminal after)
  ```
- Model names on Groq change periodically as they retire old ones. This
  guide uses `llama-3.3-70b-versatile` (free, capable, current as of 2026).
  Alternative free option: `meta-llama/llama-4-scout-17b-16e-instruct`.
  If you get a "model not found" error later, check
  https://console.groq.com/docs/models for the current free list and
  update both the test command below and MODEL in orchestrator.py.
- Test it works:
  ```
  curl https://api.groq.com/openai/v1/chat/completions \
    -H "Authorization: Bearer $GROQ_API_KEY" \
    -H "Content-Type: application/json" \
    -d '{"model": "llama-3.3-70b-versatile", "messages": [{"role":"user","content":"say hello"}]}'
  ```
  You should get a JSON reply back within a second or two.

### If you'd rather run fully offline / locally instead (optional)
This needs more RAM than a typical i5 8th-gen laptop comfortably has for
good results, but if you want to try: install Ollama (https://ollama.com)
and pull a small model like `ollama pull qwen2.5-coder:1.5b`. Expect slower,
lower-quality output than Groq's cloud model — only worth it if you have no
internet access while working.

## 3. Install Python deps
```
pip install requests
```

## 4. You're ready. No API keys, no cloud bills, no internet needed after setup.
