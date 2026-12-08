"""Decode speed over an OpenAI-compatible URL: python3 -I speed_http.py URL [runs]. Uses usage.completion_tokens."""
import json, os, sys, time, urllib.request
E = (lambda e: float(e) if e.replace(".", "").isdigit() else e)(__import__("os").environ.get("EFFORT", "0.9"))
URL, RUNS = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 3
TOPICS = ["a lighthouse keeper", "a beekeeper in winter", "a night train conductor", "a clockmaker's apprentice", "a desert cartographer"]
for topic in TOPICS[:RUNS]:
    body = {"model": __import__("os").environ.get("MODEL", "inkling-2-mini"), "messages": [{"role": "user", "content": f"Write a 600-word short story about {topic}."}],
            "max_tokens": 700, "temperature": 0, "stream": True, "stream_options": {"include_usage": True},
            "reasoning_effort": E, "chat_template_kwargs": {"reasoning_effort": E}}
    req = urllib.request.Request(URL + "/chat/completions", data=json.dumps(body).encode(), headers={"Content-Type": "application/json", **({"Authorization": "Bearer " + os.environ["API_KEY"]} if os.environ.get("API_KEY") else {})})
    t0, first, n, usage, extra = time.time(), None, 0, None, None
    with urllib.request.urlopen(req, timeout=3600) as r:
        for line in r:
            line = line.decode().strip()
            if not line.startswith("data: ") or line == "data: [DONE]":
                continue
            c = json.loads(line[6:]); usage = c.get("usage") or usage; extra = c.get("timings") or extra
            for ch in c.get("choices", []):
                d = ch.get("delta", {})
                if d.get("content") or d.get("reasoning") or d.get("reasoning_content"):
                    first = first or time.time(); n += 1
    end = time.time(); tok = (usage or {}).get("completion_tokens") or n
    print(f"{topic}: first {first - t0:.2f} s, decode {(tok - 1) / (end - first):.1f} tok/s over {tok} tok ({n} chunks) {extra or ''}")
