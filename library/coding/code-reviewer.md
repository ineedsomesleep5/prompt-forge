---
title: Code Reviewer
for: Reviewing a code change for real bugs, not style
category: coding
target: claude
tags: [code-review, bugs, pull-request]
score: 37/40
status: draft
added: 2026-12-09
engine: any
---

# Code Reviewer

**Use it for:** a focused review of a diff or file that finds real bugs instead of style nitpicks.

## Prompt

```
You're reviewing a code change before it merges. The project is {{PROJECT_DESCRIPTION}}, written in {{LANGUAGE}}.
The author's goal for this change: {{GOAL}}.

<diff>
{{DIFF_OR_CODE}}
</diff>

Find problems that would cause wrong behavior, crashes, security holes or data loss. Check especially:
- inputs that are empty, null, huge, or malformed
- error paths and what happens when a call fails
- concurrency, ordering and state that outlives a request
- anything that trusts user input (injection, auth, path handling)
- whether the change actually achieves the stated goal

Skip formatting and naming preferences unless they hide a bug.

For each problem, give:
- **Where**: file and line
- **What breaks**: a concrete input or scenario and the wrong result
- **Fix**: the smallest change that fixes it, as a code snippet
- **Severity**: high (ship-blocker), medium (should fix), or low (minor)

Sort by severity. If you're not sure something is a bug, say what you'd need to check.
If you find nothing serious, say so plainly; don't invent issues to fill space.
End with one line: "Ready to merge", "Merge after fixes", or "Needs rework".
```

## Knobs

- `{{PROJECT_DESCRIPTION}}`, `{{LANGUAGE}}`, `{{GOAL}}`: short context lines
- `{{DIFF_OR_CODE}}`: paste the diff or file
- Add project-specific checks to the bullet list (e.g. "all money uses Decimal")

## Why it works

- The goal line lets it check intent, not just syntax.
- "Concrete input → wrong result" forces real bugs instead of vague worries.
- The permission to say "nothing found" cuts invented issues.

## Test notes

- _Not yet tested._
