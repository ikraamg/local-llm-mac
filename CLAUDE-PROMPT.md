# Prompt: set up a local coding model on this Mac

Paste everything below the line into Claude Code (or another coding agent) on
the Mac you want to set up.

---

Set up a local coding model on this Mac, following
https://github.com/ikraamg/local-llm-mac. Clone it first and read README.md.
Everything there was measured on real Macs in December 2026; do not re-derive
it, and do not swap in a different model or runner unless a step below fails.

**What we are building:** Inkling 2 Mini (Thinking Machines) served by Gall
(a Rust server for this one model, OpenAI and Anthropic APIs on
`127.0.0.1:9940`), driven by the pi coding agent
(`@mariozechner/pi-coding-agent`). Gall unloads the model when idle, so it
costs ~55 MB of memory between tasks.

**Step 1: check the Mac.** Run `sysctl -n hw.memsize`, `sw_vers`,
`uname -m` and `df -h ~`. It must be Apple silicon on macOS 15 or later with
14 GB of free disk.
- 24 GB of memory or more: use the default UD-IQ3_XXS model.
- Less than 24 GB: stop and say this Mac is too small for this setup.

**Step 2: install.** Follow "Setup by hand" in README.md: Rust and Xcode
command-line tools if missing, `cargo install --git
https://github.com/ltrgoddard/gall --tag v0.2.0`, the launchd plist with
`HOME_DIR` replaced, Node 20+ and pi, then the four files from `pi/` into
`~/.pi/agent/`. Do not overwrite an existing `~/.pi/agent/models.json` or
`settings.json`: merge the `gall` provider into it and show me the diff.

**Step 3: prove it.** Each one must pass before you say it works, and show
me the output:
1. `curl -s 127.0.0.1:9940/health` answers.
2. `python3 -I bench/speed_http.py http://127.0.0.1:9940/v1 3` prints the
   decode speed. Expect roughly 25 tok/s on an M2 Air, ~70 on an M3 Max.
3. `python3 -I bench/bench_http.py http://127.0.0.1:9940/v1 bench/bench_hard.json low`
   scores 12/12 (11/12 is noise; less is a problem).
4. `bench/pi_calc_test.sh` ends with `0 failures`.
5. Wait 5.5 minutes, then `curl -s 127.0.0.1:9940/health` shows
   `"loaded":false`.

**Rules while you work:**
- The first `gall up` downloads 12.8 GB from huggingface.co. Run it in the
  background and tell me it is downloading rather than waiting silently.
- Gall listens on 127.0.0.1 only. Keep it that way: `--host` other than
  loopback needs an API key file, and I have not asked for network access.
- To restart Gall: `launchctl bootout`, then `gall down`, then
  `launchctl bootstrap`, and check `~/.cache/gall/serve.pid` changed. Bootout
  alone does not restart it.
- Never run a second model while Gall is loaded on a 24 GB Mac; it
  runs out of Metal memory and does not come back on its own.
- Keep `pi/AGENTS.md` short and keep `outward-guard.ts` installed. A small
  model with a bash tool needs the guard: the rules file alone did not stop
  it from running `git push`.

**When done**, tell me: the Mac's memory and chip, which model file you
used, the results of step 3, and anything you skipped or that failed,
as a numbered list.
