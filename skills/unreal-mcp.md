---
name: Unreal MCP (chongdashu)
url: https://github.com/chongdashu/unreal-mcp
kind: mcp-server
for: Letting an AI assistant drive the Unreal Engine editor (spawn actors, edit blueprints) through MCP
works_with: Claude Desktop, Cursor, Windsurf, other MCP clients
license: none stated
install: see the repo README
added: 2026-12-10
engine: Unreal
cost: offline tool
tested: not run here
tags: [unreal, mcp, editor, blueprints]
---

# Unreal MCP (chongdashu)

**One line:** An MCP server that lets AI assistants like Claude control the Unreal Engine editor in natural language.

## Notes

- Listed first in Kensei's 12-repo post (`toolkits/unreal-fps-game.md`).
- **Last updated April 2025** and has no license file.
- Kensei's article says Unreal Engine 5.8 now ships its own MCP server and Epic publishes a Claude Code plugin for it. We haven't verified either. If true, the built-in route is probably the one to use on 5.8; this repo is the older community option.
- The article's warnings apply to any editor MCP: treat it like running arbitrary code, commit before every session, and have the agent read back every change (a tool can report success and change nothing).
