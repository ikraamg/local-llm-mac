# A local coding model on an Apple silicon Mac

This is the local model setup we use every day: **Inkling 2 Mini**, served by
**[Gall](https://github.com/ltrgoddard/gall)**, driven by the
**[pi](https://www.npmjs.com/package/@mariozechner/pi-coding-agent)** coding
agent. It runs offline, costs nothing per token, and unloads itself when idle.

Fastest way in: open Claude Code (or any coding agent) and paste
[`CLAUDE-PROMPT.md`](CLAUDE-PROMPT.md). It carries every fact below and sets
the Mac up for you.

## What to run on which Mac

| Mac memory | Run | Why |
| --- | --- | --- |
| 24 GB or more | Gall + Inkling 2 Mini **UD-IQ3_XXS** (11.7 GB) | Gall's tested minimum is 24 GB. This is our daily setup. |

## What we measured (M3 Max, 48 GB, December 2026)

| Check | Result |
| --- | --- |
| Decode speed | 69–77 tokens/s (Gall's author sees ~25 on an M2 Air 24 GB) |
| First token | 2.6–5.8 s cold, 0.2–0.3 s warm |
| Memory | ~7 GB physical while answering, ~55 MB when unloaded |
| HumanEval (greedy) | 92.1% |
| 12 hard word problems | 12/12 |
| pi fixes a 2-bug Ruby file | 7–9 s warm, 2 turns, tests green |
| 12k-token system prompt | 30 s the first time, 2 s after (Gall saves the prefix) |

Runners we tried and dropped, all on the same model and the same tests:

- **mlx-lm (MLX 4-bit)**: 33 tok/s, holds 19 GB idle, needs a proxy to split thinking and tool calls for pi.
- **Ollama 0.40 (NVFP4)**: 20–26 tok/s, 22–25 GB loaded, 21 s cold start.
- **LocalCode (Q8)**: 25 tok/s, holds 15 GB forever (no unload).
- **Gall with Q4_K_XL**: 60 tok/s, no quality gain over IQ3_XXS.
- **Qwen4-35B-A3B on llama.cpp**: same quality, slower for pi (57 tok/s, writes 1.0–1.5x more tokens, 4–6 turns per task instead of 2). It wins only on a cold long prompt.

Quality across the five Inkling runners was a wash (HumanEval 85–92%), so the
lowest-memory fast build wins.

## Setup by hand (24 GB Mac)

1. Install Rust (`curl https://sh.rustup.rs -sSf | sh`) and Xcode command-line tools (`xcode-select --install`).
2. Install and start Gall. The first start downloads 12.8 GB.

   ```sh
   cargo install --git https://github.com/ltrgoddard/gall --tag v0.2.0
   gall up 102400 --idle-unload 300
   curl -s http://127.0.0.1:9940/health
   ```

   Or use the menu bar app from Gall's [releases page](https://github.com/ltrgoddard/gall/releases) instead.
3. Start it at login: copy `launchd/com.local.gall.plist` to `~/Library/LaunchAgents/`, replace `HOME_DIR` with your home folder, then `launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.local.gall.plist`.
4. Install pi (Node 20 or later): `npm install -g @mariozechner/pi-coding-agent`.
5. Copy the pi files into `~/.pi/agent/`:

   ```sh
   mkdir -p ~/.pi/agent/extensions
   cp pi/models.json pi/settings.json pi/AGENTS.md ~/.pi/agent/
   cp pi/extensions/outward-guard.ts ~/.pi/agent/extensions/
   ```
6. Prove it: `bench/pi_calc_test.sh` should end with `0 failures`. For speed: `python3 -I bench/speed_http.py http://127.0.0.1:9940/v1 3`.

## The pi files

- `models.json` points pi at Gall on `127.0.0.1:9940` with a 100k context.
- `settings.json` makes Gall the default, with low thinking.
- `AGENTS.md` is a short rule set for the model. Keep it short: a small model
  follows a page of hard limits better than a long handbook. Do not give it
  a file that grants it permissions (SSH, deploys, force-push).
- `extensions/outward-guard.ts` asks before any command that leaves the Mac
  or loses work (`ssh`, `git push`, `rm -r`, `gh pr create`, `curl -X POST`,
  `sudo`...) and refuses it when no one is watching. We added it because the
  rules file alone did not stop the model: asked to "fix, commit and push",
  it pushed.

## Traps we hit

- **Restarting Gall**: `launchctl bootout` + `bootstrap` does not restart it. `gall serve` runs in its own process group, and `gall up` sees the port answering and exits. Run `gall down` between them, then check `~/.cache/gall/serve.pid` changed.
- **Swapping the gall binary**: `cp` over it keeps the inode and macOS kills it (exit 137). `rm` first.
- **Two models at once**: `pi --provider X -p` without `--model` still sends to Gall's URL. With a second model loaded, Gall ran out of Metal memory and did not come back. Always pass `--model` with `--provider`.
- **`pi -p` hangs** waiting on stdin. Add `</dev/null` in scripts.
- **A `PORT` variable in your shell** (Rails sets 3000) can leak into scripts that read `${PORT:-...}`.
- **Unload is your friend**: `--idle-unload 300` frees the memory 5 minutes after the last answer. The next request reloads in about 3 s.
