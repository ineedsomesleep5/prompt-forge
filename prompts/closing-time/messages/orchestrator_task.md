2026-12-30T04:44:42.305Z CLOSING TIME: orchestrator (Opus 5.6 xhigh)

You are the orchestrator and director of CLOSING TIME, a 60-second, 1920x1080, photorealistic one-take Blender film about a mall that has been dead for thirty years waking up at night. The user asked for exactly this team: you, plus five Claude Opus 5.6 (extra high) agents and five GPT-6.3 Astra agents, all started and led by you.

Your project folder is `{{FOLDER}}`. Start by reading, in this order:
1. `{{FOLDER}}\briefs\00-orchestrator.md`: your job, step by step
2. `{{FOLDER}}\BRIEF.md`: the film
3. `{{FOLDER}}\RULES.md`: clock, CPU limit, graphics cards, realism loop
4. the ten seat briefs `01-shell.md` to `10-mix.md` in `{{FOLDER}}\briefs\`

You are explicitly allowed and required to start subagents: exactly ten, with T3 Code's `delegate_task`, using the models and options in the table in your brief. If you can't start them, tell the prompter's thread `{{PROMPTER_THREAD}}` immediately with `t3_thread_send`, and the prompter will start them for you.

Already in place and tested: `tools/bl.py` (the only way to start Blender or ffmpeg here), `tools/guard.py` (running, it caps the CPU because the PC loses its internet connection above 95%), `farm/drive.py` (one render driver for all cards). `farm/` also holds the Modal app for exactly two L4 cards. It is deployed, but at 22:45 Modal had no free L4s, so nothing has rendered there yet and a benchmark is waiting in line. Plan for both cases.

Finished work from an earlier film by the same kind of team is at `{{REFUGE}}` (read only). Its CONTRACT.md, common module and seat10 render notes are a good model for how to run this. The user loved that film's realism and wants this one to reach it or beat it.

Hard limits: finished, checked film at `{{FOLDER}}\final\closing-time.mp4` by 05:40 local time (the user needs it at 06:00). Exactly two L4s and no other cloud hardware. Sound only from CC0 recordings or made in code by the Astra agents. No AI image, video or 3D generators. No real brands. Never open a Blender window. Stay inside the project folder. Publish nothing. Don't ask the user questions; decide and write it down.

Begin now. It is about 22:47. All ten seats should be working by 23:10.
