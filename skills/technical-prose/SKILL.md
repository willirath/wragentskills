---
name: technical-prose
description: Apply a 68-rule technical prose style guide, derived from NASA KSC-DF-107, to prose written for developers. Load it before writing or editing any README, design note, method description, decision record, changelog, docstring, or comment longer than one clause, and whenever asked to review, edit, tighten, proofread, copy-edit, or style-check existing prose or documentation. Triggers on "write a README", "document this module", "add a docstring", "write up the design", "explain this in the docs", "review my writing", "is this prose too dense", "make this clearer", "style guide", and on any request to draft or revise documentation text.
metadata:
  version: "1.0"
  skill-author: Willi Rath
  last-reviewed: "2026-08-10"
---

# Technical prose style guide

`references/style-guide.md` holds 68 numbered rules, R1 to R68, in 10
sections. Rules tagged `(NASA x.y)` follow NASA KSC-DF-107 Revision F, and
rules tagged `(EXT)` go beyond it. `references/nasa-ksc-df-107.md` holds the
NASA source.

## Text the guide governs

The guide governs three kinds of text written for other developers and for
readers of a project's documentation:

- Markdown files: README, design notes, method descriptions, decision records,
  changelogs.
- Docstrings in any language.
- Comments longer than a single clause.

The guide says nothing about page layout, and nothing about code itself. Do not
apply it to identifier naming or code structure unless the user asks.

The target is prose a reader understands in one pass. Writing misses that
target by packing several claims into one sentence, or by padding a sentence
with hedges and framing. R14 to R19 cut density and R20 to R22 cut padding.

## Entry points

**Writing new prose.** Before drafting a README, a design note, a docstring, or
a long comment, run the five questions below over each sentence as you write.
Open the routing map for the concern at hand.

**Reviewing existing prose.** The user asks for a review, an edit pass, or a
style check on a file or a diff. Follow the review procedure below.

## Questions to apply first

These questions are the guide's own "Apply these first" checklist. Apply them
before opening the full guide.

1. Is the sentence 30 words or fewer, with at most one subordinate clause? (R6,
   R7)
2. Does it make one claim, with the number in one sentence and the verdict in
   the next? (R14, R15)
3. Does it name an agent and use the indicative? (R1, R3)
4. Have you deleted the framing words and the stoplist words? (R16, R25)
5. Did the rewrite grow by more than about a third? Then you padded. (R20)

Question 4 needs the stoplist, the table under R25. Read that table once
per session. It bans verdict words such as genuine, decisive, structural,
robust, and essentially.

## Routing map

Open the section of `references/style-guide.md` that covers the concern.

| Concern | Section | Rules |
|---|---|---|
| Voice, mood, agent, pronoun antecedents | 1. Voice and mood | R1–R5 |
| Sentence length, subordination, em-dashes, fragments, noun stacks, notation, headings | 2. Sentences and paragraphs | R6–R13 |
| Density, aphorism, framing, metaphor, emphasis, padding, repetition | 3. Density and aphorism | R14–R22 |
| One term per concept, identifier spelling, stoplist, standing word choices | 4. Word choice | R23–R26 |
| List parallelism, run-in labels, serial comma, semicolons | 5. Lists and parallel construction | R27–R34 |
| Words against numerals, units, ranges, decimals, percentages | 6. Numbers and units | R35–R40 |
| When to abbreviate, first-use callouts, casing, plurals | 7. Abbreviations | R41–R44 |
| Sentence case, title case, all caps, hyphenation, prefixes | 8. Capitalisation and hyphenation | R45–R52 |
| Cross-references, figure and table captions, citations | 9. Cross-references, figures, and tables | R53–R60 |
| Docstring summaries, parameter descriptions, comment content | 10. Docstrings and comments | R61–R68 |

Section 10 states which earlier sections carry over into a docstring. Sections
1 to 8 apply in full. Section 9 applies only where the docstring cites an
external source. Title case (R46) does not apply (R61).

The guide ends with a reviewer checklist of 18 yes/no items. Use it as the
final pass over a document, after the sentence-level work.

## Review procedure

1. Read `references/style-guide.md` in full. It is 513 lines, and its rules
   cross-reference each other. Partial reading produces wrong citations.
2. Read the text under review.
3. Go sentence by sentence with the five questions above. Where a sentence
   fails a question, open the section that owns the rule. Check its wording
   before you cite it.
4. Run the reviewer checklist at the end of the guide over the whole document.
   That pass catches file-level problems: heading parallelism (R13), one term
per concept (R23), and run-in label consistency (R29). 5. Report each finding
in three parts, in this order:
   - The rule number and its one-line name, for example "R15, measurement and
     interpretation in separate sentences".
   - The offending text, quoted exactly.
   - The rewrite, in full, ready to paste.
6. Count the words in each rewrite against the words in the original. Growth
   past roughly 30% means the fix padded rather than unpacked (R20). Delete
   before you split, then count again.

Do not report a finding without a rewrite. Do not report a rule number without
quoting the text it applies to.

Where the user asks for the edit rather than the report, apply the rewrites
directly and list the rule numbers you acted on.

## Cases for opening the NASA source

`references/nasa-ksc-df-107.md` reproduces three complete divisions of the NASA
source. Section 3 holds every rule the guide tags `(NASA 3.x)`. Appendix A is
the per-term usage list behind R26. Appendix B is the glossary. The source
document is approved for public release with unlimited distribution.

Open it in three cases:

- A rule tagged `(NASA x.y)` is disputed, or its wording in the guide does not
  settle the case at hand. The NASA section gives the full statement and its
  examples.
- The case falls under a NASA rule the guide summarises rather than reproduces.
  R49 and R50 both defer to NASA Table 1 for hyphenation of compounds after the
  noun. R44 defers to 3.5 for abbreviation casing.
- A rule uses a grammatical term the guide does not define. Appendix B defines
  attributive noun, compound adjective, em dash, serial comma, and suspending
  hyphen. Section 3.3 defines the indicative and imperative moods, and defers
the subjunctive to Appendix B.

Do not open it for routine review. The guide carries every rule needed for a
normal pass. The vendored source runs to 2,986 lines.

The guide's closing note, "Consult the source when in doubt", lists further
NASA sections. All of them fall inside section 3, which the vendored file
reproduces whole. `references/nasa-ksc-df-107.md` links the source PDF at the
top and lists the divisions it omits.

## Scope limits

Apply the guide to prose the project ships. Leave these kinds of text alone
unless the user asks:

- Chat replies, commit messages, and issue comments.
- Quoted text from another source, which stays as the source wrote it (R57).
- Code inside fenced blocks, including its short trailing comments (R67).
