# {{Title}}

[`prompt.md`](prompt.md) asks a coding agent for {{one paragraph: what it builds, the key elements, and the constraints that make it hard}}.

Each run delivers:

- `{{slug}}.html`: {{what the page does}}
- `{{slug}}.mp4`: {{format}}
- `stills/`: {{n}} frames from the finished video
- `NOTES.md`: the agent's notes on what it built, how it rendered, and how long it took

Before sending the prompt, `{{FOLDER}}` is replaced with the path of an empty output folder.

## Runs

| Run | First frame | Harness | Effort | Build time | Files |
|---|---|---|---|---|---|
| [{{Model (Harness)}}](generations/{{label}}/) | <img src="generations/{{label}}/stills/{{first}}.png" width="260"> | {{harness}} | {{effort}} | {{time}} | [video](generations/{{label}}/{{slug}}.mp4) · [html](generations/{{label}}/{{slug}}.html) · [notes](generations/{{label}}/NOTES.md) |

### {{Model (Harness)}}, {{date}}

{{How it was run: model, harness, effort, follow-up messages, tokens if known.}}

What reads well:
- {{specific}}

Weak spots:
- {{specific}}
