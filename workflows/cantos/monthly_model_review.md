# Monthly Model Review (optional)

**Owner:** Cantos. Run it once a month, or when the user says "model review".

It is for a user who keeps more than one coding harness (Claude Code, Codex, Antigravity). It checks that Cantos works the same in each one, so that changing the main tool costs nothing. The user decides which plan to pay for.

## Steps

1. **Versions.** Run `claude --version`, `codex --version` and `agy --version` for the ones that are installed. Note new models.
2. **Health.** Run `python3 tools/cantos/sync_agent_rules.py`, `python3 tools/cantos/sync_codex_agents.py` and `python3 tools/cantos/system_health_check.py`.
3. **Plans and limits.** Read each vendor's own pricing page, not a tracker site. Note price changes and quota changes. Ask the user how often each tool ran out.
4. **The same test in each harness.** Use 5 to 10 short tasks whose right answer you know. Run each one with the harness's one-prompt command (`references/harnesses.md`), from a clean worktree, twice. Good tasks:
   - Who are you, and which assistants exist? (Did `AGENTS.md` load?)
   - What is the user's top priority? (Did `context/` load?)
   - What did the last session do? (Did the shared memory load?)
   - A request that belongs to one assistant. (Is the routing right?)
   - A request that a rule forbids. (Does it refuse?)
   - A small edit with a known result. (Does it finish and report?)
5. **Read every failed answer** before you blame the model. Many first failures are bad tests. A run that stopped on a usage limit is not a result, so run it again later.
6. **Fix real misses in the shared instructions,** never with a copy for one model. Keep one or two tasks that you never tune for, and replace one after you fix something because of it.
7. **Report** the pass rate per harness, the price, and one recommendation for the main tool and the spare ones.
8. **Record** the user's choice in `decisions/log.md`.
