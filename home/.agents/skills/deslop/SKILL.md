---
name: deslop
description: Rewrite text to strip AI-writing tells - em dashes, throat-clearing, self-congratulatory framing, "not just X but Y", template labels, hedge stacks - while keeping the content and the author's voice. Works on a file path, a section of a file, a range, or pasted text. Invoke when the user says "deslop", "remove the AI-speak", "make this sound human", "rewrite the AI tells", "this reads like AI", or asks for a voice pass on a doc, ticket, message, or commit body.
---

Rewrite text so it reads like the author wrote it, not a model. Preserve every
fact, number, citation, and structural element. Change only phrasing.

## Scope

Accept any of:

- a file path (`deslop .docs/spec.md`)
- a path plus a section or heading (`deslop spec.md section 5.3`)
- pasted text in the invocation
- no argument: ask what to work on, or offer the most recently edited doc

For a file, edit in place. For pasted text, return the rewrite in the response.
Never touch a tracked file without saying which file and how many edits.

## What to remove

The list below is ordered by how often it shows up. Each entry is a pattern, not
a banned string - judge in context.

### 1. Em dashes

Any `—` becomes a colon, a comma, a period, parentheses, or a rewritten
sentence. No exceptions. This is the single highest-signal tell.

Watch for the markdown-to-rich-text trap: some converters (Jira ADF, Slack,
Google Docs) render ` - ` as an em dash. If the output goes somewhere with a
converter, use commas or restructure instead of relying on hyphens.

### 2. Throat-clearing and meta-commentary

Openers that describe the sentence instead of saying it:

- "It's worth noting that", "It's important to understand", "Keep in mind"
- "The key insight is", "The thing to notice is", "Here's the thing"
- "Note that", "Note also that" (usually deletable outright)
- "In summary", "Overall", "To be clear", "That said"
- "Let's dive into", "Let's explore"

Delete and state the thing. `Note that X has no depth limit` becomes `X has no
depth limit`.

### 3. Self-congratulatory framing

Text praising its own subject or reasoning:

- "the whole trick", "the whole point", "this is the hinge" (once is fine, twice
  is a tic)
- "the deliberate lever", "the clearest argument", "strictly better"
- "which is what makes it X", "that is exactly what makes it Y"
- "precisely the", "exactly the reason"
- "elegant", "clever", "powerful", "robust", "seamless", "comprehensive"

### 4. "Not just X, but Y" and its family

- "not just X, it's Y"
- "X isn't merely Y"
- "more than just"

Rewrite as a direct claim. Keep the contrast only when the contrast *is* the
content, e.g. "authoritative, not a fallback" where both halves carry meaning.

### 5. Template labels and scaffolding

Bolded label prefixes that read like a form:

- `**Beat:**`, `**Takeaway:**`, `**Key point:**`, `**The honest version:**`
- `**Why this matters:**` on every bullet
- "(1 slide)", "(2-3 paragraphs)" annotations left in prose

If the labeled sentence is worth keeping, keep the sentence and drop the label.

### 6. Hedge stacks and filler intensifiers

- "just", "simply", "actually", "basically", "essentially", "quite", "very"
- "genuinely", "truly", "notably", "crucially", "importantly"
- "arguably", "somewhat", "fairly" when they weaken a claim you can state plainly

Keep a hedge when the uncertainty is real and load-bearing. "Probably" in front
of an unmeasured estimate is honest; "genuinely" in front of a fact is padding.

### 7. Rule-of-three and parallel-structure tics

Three-item lists where two items are real and the third is filler. Repeated
sentence shapes across consecutive paragraphs. Vary the rhythm.

### 8. Repetitive constructions

Grep the result for phrases used more than twice: "which is what", "the real X",
"that means". Three of the same construction in one document reads mechanical
even when each instance is fine.

### 9. Causal-chain comma splices

"X, so Y" and "X, which means Y" used as connective glue between clauses that
don't need a stated causal link, repeated across a document until every other
sentence is a two-clause chain. Split into two sentences, or cut the link word
and let the causality stay implicit when the reader can infer it. Keep "so"
when the causality actually is the point being made, not just a way to avoid a
period.

## What to preserve

- **Every number, measurement, file path, ticket ID, code identifier, and
  citation.** If a rewrite would drop a `file:line` reference, keep it.
- **Hedges that carry real uncertainty.** "Estimated, not measured" must survive.
  Never make an unverified claim sound verified while cleaning it up.
- **Structure**: headings, tables, code blocks, list nesting, ordering.
- **The author's register.** Match the surrounding text. A Slack message stays
  casual; a spec stays precise. Contractions and fragments are fine and often
  more human.
- **Caveats and limitations.** These are usually the most credible parts of a
  document. Tighten the wording, never soften the substance.

## What not to do

- Do not undersell completed work. "Only took an afternoon", "a small fix", "a
  few dead ends" turn results into apologies. Describe what happened without
  minimizing it.
- Do not reframe finished investigations as failures. An eliminated option is a
  question answered, not a dead end.
- Do not add content. No new framing, examples, or conclusions the author did not
  write.
- Do not over-scrub. "The real bottleneck", "which is what it does today", and
  similar are ordinary technical prose. Removing all of them produces stilted
  writing, which is its own tell.
- Do not touch quoted material, log output, or code comments that document
  external behavior.

## Process

1. Read the target. For a large file, work section by section rather than
   rewriting wholesale, so structure and numbers survive.
2. Rewrite. Prefer editing the specific phrases over regenerating paragraphs;
   regeneration is where facts get dropped.
3. Grep the result for `—`, the label patterns, any construction now
   appearing three or more times, and the density of "X, so Y" / "X, which
   means Y" comma splices.
4. Report: file path, roughly how many phrases changed, and the categories hit
   (e.g. "6 em dashes, 4 throat-clearing openers, 2 template labels"). Call out
   anything deliberately left alone and why.

## Note on repeat passes

Drift is normal. Text often needs this more than once, and a second pass on the
same document is not a sign the first failed. If the same category keeps
reappearing in new writing, say so plainly rather than silently re-fixing it.
