# AGENTS.md

Read ~/Projects/superagent/skill/SUPERAGENT.md first. It is the standing rule set:
skill-first, brief each child agent, isolated worktrees, verify before claiming
done, no force-push, no destructive git, no secrets.

## What this is
Python and Go WhatsApp assistant (mosaic-mvp).

## How to run it
no entry point documented

## Tests
see tests/ (framework not pinned)

## Working rules
- Keep new work on a branch or an Orca worktree, never straight on main.
- .claude/skills/super-agent is a symlink to the shared skill. Do not copy it.
- Update README.md when the state of the project changes.
