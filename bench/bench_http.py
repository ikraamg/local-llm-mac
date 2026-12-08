"""bench.py over an OpenAI-compatible URL: python3 -I bench_http.py http://127.0.0.1:9940/v1 bench_prompts.json [effort]"""
import json, os, re, sys, time, urllib.request

URL, PROMPTS = sys.argv[1], sys.argv[2]
EFFORT = (lambda e: float(e) if e.replace(".", "").isdigit() else e)(sys.argv[3] if len(sys.argv) > 3 else "0.9")


def run(prompt, max_tokens):
    body = {"model": os.environ.get("MODEL", "inkling-2-mini"), "messages": [{"role": "user", "content": prompt}], "max_tokens": max_tokens,
            "temperature": 0, "stream": True, "stream_options": {"include_usage": True}, "reasoning_effort": EFFORT}
    req = urllib.request.Request(URL + "/chat/completions", data=json.dumps(body).encode(), headers={"Content-Type": "application/json", **({"Authorization": "Bearer " + os.environ["API_KEY"]} if os.environ.get("API_KEY") else {})})
    start, first, text, reasoning, chunks, usage, raw = time.time(), None, "", "", 0, None, ""
    with urllib.request.urlopen(req, timeout=3600) as r:
        for line in r:
            line = line.decode().strip()
            if not line.startswith("data: ") or line == "data: [DONE]":
                continue
            c = json.loads(line[6:])
            usage = c.get("usage") or usage
            for ch in c.get("choices", []):
                d = ch.get("delta", {})
                piece = (d.get("content") or "") + (d.get("reasoning_content") or d.get("reasoning") or "")
                if piece:
                    first = first or time.time()
                    chunks += 1
                text += d.get("content") or ""
                reasoning += d.get("reasoning_content") or d.get("reasoning") or ""
    end = time.time()
    tokens = (usage or {}).get("completion_tokens") or chunks
    return {"text": text, "reasoning": reasoning, "ttft": first - start, "tokens": tokens,
            "tps": (tokens - 1) / (end - first), "src": "usage" if usage else "chunks"}


s = run("Write a 600-word short story about a lighthouse keeper.", 700)
print(f"speed: first token {s['ttft']:.2f} s, decode {s['tps']:.1f} tok/s over {s['tokens']} tokens ({s['src']})")
leaks = re.findall(r"<\|[a-z_]+\|>", s["text"] + s["reasoning"])
print(f"stray markers in story: {len(leaks)}, reasoning chars {len(s['reasoning'])}")

right = 0
for item in json.load(open(PROMPTS)):
    s = run(item["q"], 4096)
    got = (re.findall(r"Answer:\s*\$?([\d.]+)", s["reasoning"] + s["text"]) or ["?"])[-1].rstrip(".")
    right += got == item["a"]
    print(f"{'OK ' if got == item['a'] else 'BAD'} want {item['a']} got {got} ({s['tokens']} tok, {s['tps']:.0f} tok/s, first {s['ttft']:.2f} s)")
print(f"score {right}/{len(json.load(open(PROMPTS)))}")
