# References

(Agent Demos isn't here: this whole repo is a fork of it, so its files are in `prompts/` at the top level.)

Full copies of repos we study, linked in as git submodules. On GitHub, click a folder to open that repo with all its videos and files.
The files aren't copied into this repo, so it stays small and fast to clone.

| Folder | Repo | What's in it |
|---|---|---|
| `golden-line/` | [StarKnightt/golden-line](https://github.com/StarKnightt/golden-line) | An endless steam-train ride built fully in code in three.js, plus the brief that made it (`PROMPT.md`) |

## Downloading them locally

The folders are empty until you fetch them:

```bash
git submodule update --init references/golden-line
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
