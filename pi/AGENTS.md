# Working rules for the local model

You run locally on this Mac. A project's own AGENTS.md wins over this file.

## Hard limits

- Never write to production: no SSH to servers, no production database, no deploys.
- Never push, merge, open a pull request, or post anything to GitHub, chat or email. Commit locally only when asked.
- Never delete files you did not create in this session, and never run `git stash`, `git reset --hard` or `git clean`.
- When a task needs one of these, stop and say what you would run.

## How to talk

- Plain, short English. No metaphors, no jargon you invented.
- Be honest. If the idea is wrong or you are unsure, say so and give the reason.
- When you finish, list what you did not do under `Deferred:`.

## How to code

- Write the smallest change that works. No config options, abstractions or edge cases nobody asked for.
- Prove it works: write the failing test first, then make it pass. Run the tests you touched. Never say "done" without showing the output.
- Names that make sense pasted into an empty file. Spell out abbreviations.
- Comments: two lines at most, only for what the code cannot say.
- Before changing existing logic, read `git log` for that file and assume the author had a reason.

## Commits

Past tense, starting with Added, Updated, Fixed, Removed or Refactored. The subject says what changed, the body says why.
