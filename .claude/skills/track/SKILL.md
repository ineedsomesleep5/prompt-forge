---
name: track
description: Add an open-source project, tool, repo or cool build to the reference catalog. Use when the user shares a GitHub link or names a project they want to remember.
---

# Track a project

The project: $ARGUMENTS

1. Open the project (repo page or README). Take the name, one-line description, and license from the source. If you can't reach it, say so and mark unknown fields `unknown`; don't invent facts.
2. Check `projects/README.md` so you don't add a duplicate. If it's already there, update that entry instead.
3. Fill `templates/project.md` and save as `projects/<kebab-name>.md`. In "Why it's interesting", say what we could learn or borrow, not just what it is.
4. Run `python3 scripts/build_index.py` and commit.
5. Reply with one line confirming what was added and why it's useful.
