# The Forge Method

How we turn "I need a prompt for X" into a prompt that works the first time.

**Write in the house style first: `house-style.md`.** It decides the voice, the length and the section order. This page covers intake, general building blocks, and notes per model.

## 1. Pin down the job (intake)

Answer these, from the request or by asking (max 3 questions):

| Question | Why it matters |
|---|---|
| **What is the output?** A doc, code, an image, a JSON object, a decision? | Decides the format section |
| **Who or what consumes it?** A person, a script, another model? | Decides tone and strictness |
| **Which model or tool runs it?** Claude, GPT, Midjourney, Sora, Suno... | Decides syntax and length (see section 5) |
| **What does great look like?** An example, a standard, a reference | Becomes success criteria or examples |
| **What goes wrong today?** | Becomes the constraints |

## 2. Build it from these blocks (in this order)

Use only the blocks the job needs. Short prompts are fine when the job is simple.

1. **Context**: the situation, the audience, and *why* the task matters. Models follow reasons better than rules.
2. **Task**: one clear sentence on what to do. Lead with the verb.
3. **Inputs**: the material to work on, wrapped in tags (`<document>`, `<code>`, `<notes>`) so it can't be confused with instructions.
4. **Steps** (if the task has stages): a numbered list.
5. **Standards**: what "good" means here, stated positively ("write in plain words a 12-year-old follows"), not only "don't" rules.
6. **Examples** (if format or style is hard to describe): 1-3, varied, wrapped in `<example>` tags. Say they show the pattern, not content to copy.
7. **Output format**: exactly what to return and nothing else. For machine-read output, give the schema.
8. **Edge cases**: what to do when input is missing, ambiguous, or out of scope.

## 3. Write it well

- Say what to do, not only what to avoid.
- Give the reason behind any rule that isn't obvious.
- Be specific: numbers, names, lengths, audiences. "Short" means nothing; "under 120 words" means something.
- Don't shout. ALL CAPS and "CRITICAL!!!" make modern models overreact. Plain, calm instructions work better.
- One idea per sentence. No filler like "You are a world-class expert" unless the role actually changes the output.
- Put long documents **before** the question, and the question at the end.
- Use `{{PLACEHOLDERS}}` for every part the user will swap out.

## 4. Check it

Score it with `quality-rubric.md`. Fix anything under 4. Then read it as the model would:
"If this was the only thing I knew, would I know exactly what to produce?"

## 5. Model-specific notes

**Claude**: Responds well to XML tags, context and reasons, and explicit output formats. For hard reasoning, ask it to think in `<thinking>` tags before answering (or turn on extended thinking). It follows instructions literally, so ask for the full scope you want ("include every edge case", "go beyond the basics").

**GPT-family**: Markdown headers work well for structure. State the output format at both the start and the end of long prompts.

**Any chat LLM, as a system prompt**: Put identity, scope, tone and hard rules in the system prompt; put the task material in the user turn.

**Image models (Midjourney, Flux, DALL-E, Imagen)**: Write a description, not instructions. Order: subject → action/pose → setting → composition/camera → lighting → style/medium → color palette → mood. Name the lens and shot type ("35mm, low angle, shallow depth of field"). Midjourney params go at the end (`--ar 16:9 --style raw --v 7`).

**Video models (Sora, Veo, Runway, Kling)**: Describe one shot at a time: subject, action over time, camera movement, setting, lighting, style, duration. Say how the camera moves ("slow dolly in", "handheld tracking shot"). Keep each shot to one main action.

**Music models (Suno, Udio)**: Genre + subgenre, tempo/BPM, mood, instruments, vocal type, structure tags (`[Verse]`, `[Chorus]`).
