# Slimming Claude Code's startup context

[繁體中文](README.zh-TW.md)

What we measured when trimming the context Claude Code loads before you type anything.
One machine, one setup, Claude Code 2.1.358, December 2026. Your numbers will differ; check with `/context`.

| Change | Before → after | Saved | Trade-off |
|---|---|---|---|
| Rarely used skills set to `name-only`, shorter memory index | 22.3k → 18.5k | **3.8k** | Those skills lose their description, so auto-triggering may get worse (not tested) |
| Artifacts disabled | 33.1k → 24.3k | **8.8k** | Can't publish or update artifacts in that session |
| Unused connectors disconnected | 23.2k → 23.2k | **0** | Lose features for nothing |

Each row is its own before/after pair under its own conditions (headless vs. interactive), so don't compare totals across rows.
The artifacts row is a single interactive run, and about 0.7k of its difference was in conversation messages rather than fixed overhead.

## Artifacts off by default, on when needed

Add to `~/.zshrc` or `~/.bashrc`:

```sh
alias claude='CLAUDE_CODE_DISABLE_ARTIFACT=1 claude'  # everyday
alias clw='command claude'                            # when you need artifacts
```

You can't switch mid-session: exit, then `clw -c` to continue the same conversation.
Anything that launches Claude Code without your shell aliases still has artifacts on.
The variable is documented under [Disable artifacts](https://code.claude.com/docs/en/artifacts).

## Skills as name-only

In `~/.claude/settings.json`, list the skills you rarely use:

```json
{
  "skillOverrides": {
    "pdf": "name-only",
    "xlsx": "name-only"
  }
}
```

You can still run them with `/name`. See the [skills docs](https://code.claude.com/docs/en/skills).

## The bigger saving

Every model call re-reads the whole conversation. `/clear` after each finished task usually matters more than any of the above.
