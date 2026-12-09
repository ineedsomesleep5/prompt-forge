# Quality Rubric

Score each line 1-5. A prompt goes in `library/` only when every line is 4 or higher.

| # | Dimension | 1 (weak) | 5 (strong) |
|---|---|---|---|
| 1 | **Clarity of task** | You have to guess what's wanted | One reading tells you exactly what to produce |
| 2 | **Context** | No situation, audience or purpose | The model knows who it's for and why it matters |
| 3 | **Specificity** | Vague words ("good", "short", "detailed") | Concrete lengths, standards, names, examples |
| 4 | **Output format** | Format left to chance | Exact shape defined; easy to parse or paste |
| 5 | **Edge cases** | Breaks on odd or missing input | Says what to do when input is missing, unclear, or out of scope |
| 6 | **Economy** | Filler, repetition, shouting | Every sentence earns its place |
| 7 | **Reusability** | Hard-coded to one case | Swappable parts are `{{PLACEHOLDERS}}` |
| 8 | **Model fit** | Ignores how the target model reads prompts | Uses the target's conventions (see forge-method section 5) |

**Score line format** (used in frontmatter and replies):
`clarity 5 · context 4 · specificity 5 · format 5 · edges 4 · economy 5 · reuse 4 · fit 5 → 37/40`

**Testing.** The rubric checks the text. Results check the prompt. When it matters, run the prompt on 3+ different real inputs, including one awkward one, and note what happened in the prompt's `## Test notes` section.
