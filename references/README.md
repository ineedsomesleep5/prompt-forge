# References

Full copies of repos we study, linked in as git submodules. On GitHub, click a folder to open that repo with all its videos and files.
The files aren't copied into this repo, so it stays small and fast to clone.

| Folder | Repo | What's in it |
|---|---|---|
| `agent-demos/` | [RezAIT00/agent-demos](https://github.com/RezAIT00/agent-demos) | 60+ fixed build briefs for coding agents, and what each model built from them (HTML, MP4 videos, stills, notes). About 7.5 GB |
| `golden-line/` | [StarKnightt/golden-line](https://github.com/StarKnightt/golden-line) | An endless steam-train ride built fully in code in three.js, plus the brief that made it (`PROMPT.md`) |

## Downloading them locally

The folders are empty until you fetch them. Get one (agent-demos is big, so make sure you have the space):

```bash
git submodule update --init references/golden-line
```

```bash
git submodule update --init references/agent-demos
```

Pull their latest changes later:

```bash
git submodule update --remote
```

## Adding another

```bash
git submodule add https://github.com/OWNER/REPO references/REPO
```

Then add a line to the table above and a `projects/` entry with `/track`.
