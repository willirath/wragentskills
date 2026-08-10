# Technical prose style guide

This guide governs prose written for other developers and for readers of a project's
documentation. It applies to three kinds of text:

- Markdown files: README, design notes, method descriptions, decision records, changelogs.
- Docstrings in any language.
- Comments longer than a single clause.

It says nothing about page layout, and nothing about code itself.

Its target is prose a reader understands in one pass. Writing misses that target in two ways.

**Density.** A dense sentence packs a claim, its reason, and its consequence into one clause,
or appends one qualification after another. It takes little space on the page. The reader has
to unpack it before using it.

**Padding.** A padded sentence hedges, or tells the reader that a fact matters instead of
stating the fact, or repeats what the page already says. It takes a lot of space on the page.
The reader has to discard the filler before using it.

Section 3 gives rules against both. R14 to R19 cut density and R20 to R22 cut padding. Both
sets apply to every sentence.

**Source.** Rules tagged `(NASA x.y)` follow the *Technical Documentation Style Guide*,
KSC-DF-107 Revision F, John F. Kennedy Space Center, 8 July 2017. It is public and approved
for unlimited distribution. Section numbers throughout refer to that document, so any rule can
be checked or expanded at its source. Rules tagged `(EXT)` go beyond it. Pairs below are
marked `before → after`.

## Apply these first

1. Is the sentence 30 words or fewer, with at most one subordinate clause? (R6, R7)
2. Does it make one claim, with the number in one sentence and the verdict in the next? (R14, R15)
3. Does it name an agent and use the indicative? (R1, R3)
4. Have you deleted the framing words and the stoplist words? (R16, R25)
5. Did the rewrite grow by more than about a third? Then you padded. (R20)

---

## 1. Voice and mood

**R1. Descriptive prose is indicative. (EXT)** Does a sentence describing what the software
does start with a bare verb? Name the component and conjugate the verb.

- "Index the small polygons and query with points instead." → "Stage 3 indexes the small polygons and queries the index with the sample points."

**R2. Instructions are imperative. (NASA 3.3)** Use the bare verb where the reader is being
told to do something. That covers installation steps, setup, and runbooks, and nothing else.

**R3. Use active voice with a named agent where the agent is known and matters. (NASA 3.3)**
Ask "who does this?" and look for the answer in the sentence: the stage, the script, the
parser, the caller. Keep the passive where the agent is genuinely unimportant, because forcing
an agent into every sentence loses the focus of the sentence.

- "No threshold is applied and no default is baked in." → "The pipeline applies no threshold and stores no default."

**R4. An abstract noun may be the subject only when it names a thing in the system. (EXT)**
Named objects pass: the cache, the parser, the index, the queue. A nominalised action standing
in for a component named in the same paragraph fails: the merge, the subdivision, the
attribution, the validation.

- "Subdivision is done per segment, by splitting into *n* equal parts." → "Stage 4 subdivides each segment separately into *n* equal parts."

**R5. Every demonstrative pronoun has a noun antecedent on the page. (NASA 3.7.1)** Does a
sentence open with "That is" or "This is" pointing at a whole preceding clause? Name the
thing. First person plural is correct when the team reports its own findings; second person is
correct in instructions.

## 2. Sentences and paragraphs

**R6. No sentence over 30 words.** Count them.

**R7. At most one subordinate clause per sentence, and never both a parenthetical aside and a
contrastive clause in one sentence. (EXT)**

**R8. At most one em-dash construction per sentence, and never a second qualification appended
by dash. (EXT)**

- (37 words) "This is honest about the model's own resolution — a 5 km cell cannot resolve a sharper transition than that anyway — but it does mean the output should not be read as a sub-cell-scale quantity." → (31 words) "A 5 km cell cannot resolve a sharper transition in any case, so the smoothing scale matches the model's own resolution. Do not read the output as a sub-cell-scale quantity."

**R9. Write in complete sentences. (EXT)** A fragment is permitted only as the introduction
immediately before a list or table whose items complete it grammatically. A fragment followed
by prose, or standing alone as a paragraph or table cell, is not.

- "One value per record. No threshold, no default." → "Each record carries one value. The pipeline applies no threshold and stores no default."
- "**Effect.** Negligible on small inputs:" → "**Effect.** The choice changes little on small inputs."

**R10. Break a stack after the third consecutive noun. (NASA 3.8.1)** Count the nouns, then
rewrite with a prepositional or infinitive phrase. Attributive nouns are singular unless the
compound is an established exception (NASA 3.8.2).

- "nearest-neighbour lookup per raster land cell is sufficient" → "it is enough to look up the nearest neighbour for each land cell of the raster"

**R11. Use notation where it is shorter than words, and define it on first use. (EXT)** Inline
code, mathematical notation, and pseudocode all belong in running prose when they are more
concise than the equivalent English.

Three conditions:

- The symbol is either standard for the audience or defined where it first appears.
- The notation is genuinely shorter. Prose that spells out an expression symbol by symbol is worse than the expression.
- The notation does not hide a step the reader needs. Notation abbreviates an argument; it does not replace one.

Examples that pass:

- "The hazard is `p = 1 - exp(-dt / tau)` per step." Shorter than the English, and standard.
- "The merged region is `fine ∪ (coarse \ fine_bbox)`, where `\` is set difference." Pseudocode, with the one non-obvious symbol defined.
- "Values above `0.5` reproduce the binary classification exactly."

Examples that fail:

- "The result is the union of A and B minus the intersection of B and C, all intersected with D." Write the expression instead.
- "Apply `f ∘ g ∘ h⁻¹` to each element." Three symbols, none defined, and the reader cannot check the claim.

**R12. A heading names its subject. (EXT)** A heading is a noun phrase or a plain declarative
naming the subject. It does not compress the section's argument and does not use the
not-X-but-Y form.

| Before | After |
|---|---|
| `## The output is a fraction, not a class` | `## What the output stores` |
| `## Wet means depth not null — flats included` | `## Definition of a wet cell` |
| `## A trap worth knowing about` | `## Rejected input format` |
| `## k = 2` | `## Choice of subdivision factor` |

**R13. Headings at the same level are parallel. (NASA 3.11)** Do all headings at one level in
a file share a grammatical form, and do sibling files use the same form?

## 3. Density and aphorism

This is the central problem the guide exists to fix. R14 to R19 attack it. R20 to R22 are the
counterweight: the target is concise technical prose, not padded prose.

**R14. One claim per sentence. (EXT)** Does the sentence carry a claim, its reason, and its
consequence at once? Split it.

- (24 words) "Where forest dominates, rock dominates with it and beaches are absent. That is the shield coast, and forest → wall is right there." → (29 words) "Where forest dominates the samples, rock is also common and beaches are almost absent. That pattern is a crystalline shield coast, and it supports mapping forest to the hard class."

**R15. Give the measurement one sentence and its interpretation the next. (NASA 3.1)** Do a
number and a verdict on that number share a sentence, joined by a dash or a comma?

- (34 words) "3% of records sit between 0.35 and 0.65 — genuinely mixed at this scale, and what a binary call would decide by coin flip. Another 5% is merely leaning." → (42 words) "3% of records have a value between 0.35 and 0.65. At this scale those cases are genuinely mixed, so a binary call would decide them close to arbitrarily. A further 5% leans to one side without being near-pure."

**R16. Delete framing that tells the reader a fact is significant. (EXT)** Does the sentence
contain "worth knowing", "the thing to know", "honest", "what we actually want", "the real
question", or "X matters"? Delete the frame and state the fact.

- "Honest caveats, not footnotes:" → "Caveats:"

**R17. Do not invert when the rejected reading is a strawman. (EXT)** Is the negated term
something a reader would actually have assumed? "The layer maps presence, not absence" and
"Segments are equal in angle, not in metres" pass, because absence and metres are real
candidate readings. "That is not noise around a shared answer, it is a structural
disagreement" fails, because no reader proposed noise. State the positive fact and stop. Do
not append the rejected reading as an extra sentence.

**R18. Do not carry a technical point in a metaphor. (NASA 3.1)** Does the word describe the
mechanism or a picture of it? Lead with what the code does, then give the mechanism. A
metaphor reused for several distinct mechanisms also breaks NASA 3.2.a, which requires one
term per concept.

- "The formula currently sets the factor to 1, leaving a deliberate seam for a real implementation. This module fills that seam." → "This module provides an implementation of the trapping factor. The formula sets that factor to 1 until an implementation is supplied, so supplying one changes no other term."

**R19. Emphasis policy. (EXT)** Bold is not an emphasis device inside a sentence.

Allowed:

- A run-in bold label starting a paragraph or list item.
- A bold column header.
- A blockquoted `NOTE` block.
- Sentence position. The load-bearing fact goes last in its sentence and first in its paragraph.

- "| `length_m` | segment length — **always weight by this** |" → "| `length_m` | Segment length in metres. Weight every length statistic by this column. |"

**R20. A rewrite may grow by about a third, not more. (EXT)** Count the words before and
after. Unpacking costs some words; growth past roughly 30% means you added words instead of
unpacking. Delete before you split.

- Dense (18 words): "The merge asserts its own invariant: merged water inside the fine grid's land, within its bounding box, must be zero."
- Over-corrected (46 words): "It is important to note that, in general, the merge operation is essentially designed in such a way that it asserts an invariant of its own, namely that there should be no merged water located inside the land of the fine grid within its bounding box."
- Correct (28 words): "Stage 2 checks one invariant after merging: inside the fine bounding box, no cell that the fine grid resolves as land may be water in the merged region."

**R21. Delete padding, hedging, and throat-clearing. (EXT)** Does deleting the phrase change
any fact?

| Delete or replace | Write instead |
|---|---|
| in order to | to |
| the fact that | that, or because |
| It is important to note that, It should be noted that | nothing; state the fact |
| there is, there are (expletive opening) | a sentence with a real subject |
| prior to, subsequent to | before, after |
| due to (as an adverb phrase) | because of, as a result of |
| as per | according to |
| utilize, utilization | use |
| including but not limited to | including |
| and/or | or, or "A, B, or both" |
| basically, simply, of course, obviously | nothing |

**R22. Do not restate a fact already given in the same document.** Does the sentence add a
number, a mechanism, or a consequence not already on the page? State a fact once and
cross-reference the rest (R53).

## 4. Word choice

**R23. One thing, one term. (NASA 3.2.a)** A value has one name, and that name is the one the
code uses. It is not "the product", "the fraction", "the score", and "the output" by turns.
The same discipline applies to every parameter, threshold, and rule the document names.

- "Every attributed value is a genuine composition — there is no fallback returning a bare 0 or 1." → "Every attributed value is computed from evidence on both sides. No fallback returns a bare 0 or 1."

**R24. Name identifiers exactly as the code spells them. (NASA 3.2.c)** Write the flag, the
column, and the path character for character, in backticks.

**R25. Stoplist: verdict words that carry no evidence. (EXT)** Each of these asserts a
judgement the sentence does not support.

| Word | Problem | Write instead |
|---|---|---|
| genuine, a genuine X | asserts value without evidence | say what the value is computed from |
| honest, honest caveat | frames the author, not the data | state the fact |
| decisive, critical | verdict without a size | give the size of the effect |
| material, immaterial, materially | verdict without a number | give the number |
| structural, fundamental | names no mechanism | name the mechanism |
| correctly, properly (of your own code) | approval of your own work | state what the code does |
| taken at face value | metaphor for a rule | state the rule |
| actually, essentially, outright, simply | filler | delete, or give the number |
| robust, clean, elegant | taste presented as fact | give the property you mean |

**R26. Standing word choices. (NASA Appendix A)**

| Write | Not | Note |
|---|---|---|
| that (essential clause, no commas), which (non-essential, commas) | which for an identifying clause | that/which |
| ensure only where you would write guarantee | ensure as a synonym for help | same caution for optimize, maximize, minimize, prevent |
| affects, results in, influences, changes; when the effect is known, delays, improves, increases, reduces, damages | impact, outside forceful physical contact | impact |
| problem, concern, factor | issue | issue |
| see, consult, refer to, cite | reference as a verb | reference |
| work with, use | interface with | interface |
| approximately | about, around | not with a precise value, never paired with "estimate" |
| the files, or one or more files | the file(s) | parenthetical plurals |
| half as heavy as | two times less heavy than | times less than |
| written, oral, spoken | verbal | verbal |
| website, one word, lowercase outside titles | web site, Website | website |
| verbiage only for excessive text | verbiage as a synonym for text | verbiage |
| its (possessive), it's (it is, it has) | it's as a possessive | its |
| e-mail | email | e-mail |
| employees, engineers, technicians | personnel with a number | personnel is allowed as an attributive noun |
| and | & | the ampersand belongs only inside an abbreviation |

## 5. Lists and parallel construction

**R27. All items in a list are the same grammatical unit. (NASA 3.11.1.a)** All complete
sentences, or all phrases, or all subordinate clauses.

**R28. All items have the same structure. (NASA 3.11.1.b)** All statements, or all commands,
or all questions.

- "- **threshold** — a cut at 0.5 reproduces the binary result, and needs no schema change; or / - **go continuous** — interpolate between the two ends …" → "- **Threshold.** A cut at 0.5 reproduces the binary result, with no change to the schema. / - **Interpolate.** A continuous value between the two ends requires a change to that branch."

**R29. Inline headings are all or none. (NASA 3.11.2.3.b)** Do all run-in labels in a section
share one grammatical form and one punctuation? Fix one label set per document, for example
**Problem.**, **Approach.**, **Evidence.**, **Known limitation.**, and reuse it in every entry.

**R30. At least two items at every list level. (NASA 3.11.2.2.a)**

**R31. Punctuate a list by writing it as a running paragraph first. (NASA 3.11.2.3)** If the
introduction is a complete sentence, end it with a colon. If it only begins a sentence that
the items complete, give it no end punctuation and no colon.

**R32. Use the serial comma in every series of three or more items. (NASA 3.10.1)**

- "forest, grassland, heath or cropland" → "forest, grassland, heath, or cropland"

**R33. Use semicolons between items when the items themselves contain commas. (NASA 3.10.2)**

- "site A 52% forest / 20% rock / 1.5% sand, site B 48% / 18% / 0.3%" → "site A, 52% forest, 20% rock, 1.5% sand; site B, 48% forest, 18% rock, 0.3% sand"

**R34. Repeat the signal word when the items are modified differently. (NASA 3.10.3.a)**

- "it is kept because it is cheap, already scripted, and covers the whole domain" → "it is kept because it is cheap, because it is already scripted, and because it covers the whole domain"

## 6. Numbers and units

**R35. Write counts of zero through nine in words and counts of 10 or greater in numerals.
(NASA 3.16.1.e, 3.16.1.f)** If a sentence mixes counts in one category and any is 10 or
greater, write them all in numerals (NASA 3.16.1.h).

**R36. Carve-out for technical values. (EXT)** Parameter values, code identifiers, version
numbers, exponents, and counts of code objects stay in numerals at any size: `k = 2`, "splits
into 2 parts", "7 cells", "50 segments". Apply R35 only to counts in ordinary prose.

**R37. Do not repeat a spelled-out number as a numeral in parentheses. (NASA 3.16.1.j)** Write
"one argument", not "one (1) argument".

**R38. A value that modifies a noun takes a singular unit. Hyphenate a spelled-out unit, and
leave a unit symbol unhyphenated. (NASA 3.16.1.c, 3.16.2.d)** Write "a 10-step process", "a
4-day run", "a 5 km cell". The hyphen joins words, so it applies when the unit is a word. A
unit symbol keeps the space that separates it from its value, so "5 km cell" is right and
"5-km cell" is wrong.

**R39. Repeat the unit in a series and on both sides of a range, in running prose. (NASA
3.16.2.k)** In a table, an axis label, or a code comment aligned to a column, an en-dash range
with one trailing unit is permitted, so `420–465 m` may stand (EXT carve-out). Repeat the unit
where the range spans two units, or where the reader could misread which quantity it attaches
to.

**R40. Write a decimal below 1 with a leading zero, write factors and ratios as numerals, and
put the percent symbol against the value and on every value in a series. (NASA 3.16.2.l,
3.16.2.m, 3.16.4)** Write `0.527`, "a factor of 3", "41.8% / 47.6%". Use "percentage" where
there is no value.

## 7. Abbreviations

**R41. Abbreviate only where the abbreviation earns its place. (NASA 3.5.2.a)** A term that
appears a few times needs no abbreviation, unless the abbreviation replaces a long phrase or
the reader recognises the abbreviation faster than the term.

**R42. Introduce an abbreviation in parentheses at its first appearance in running text, not
in a heading or caption. (NASA 3.5.2.b, 3.5.2.c)** Repeat the callout at the first appearance
in the body if the term appeared in an introduction, and again after a long absence.

**R43. One abbreviation, one meaning per document. (NASA 3.5.2.f)** Do not coin an
abbreviation that already carries a strong association.

**R44. Casing and plurals. (NASA 3.5.1.c, 3.5.3.a, 3.5.4, 3.5.5)** Most initialisms are
capitalised, and most initialisms for units of measure are not. Form a plural with a bare
lowercase `s` and a possessive with `'s`: `CPUs`, `NASA's`. Unit abbreviations stay singular:
`10 km`, not `10 kms`. Never spell out an abbreviation the audience reads as a word, such as
`U.S.`, `NATO`, or `GPU`, and do not list those among abbreviations.

## 8. Capitalisation and hyphenation

**R45. Running text is sentence case. (NASA 3.12.1)** Do not capitalise a common noun. Do not
capitalise a term because its abbreviation is capitalised: write "the mixed-layer depth
(MLD)". The hyphen there is R48, not a capitalisation rule; "mixed layer" modifies "depth".

**R46. Headings and captions are title case. (NASA 3.12.2)** Capitalise first and last words,
nouns, verbs, pronouns, adjectives, adverbs, and conjunctions or prepositions of five letters
or more. If any part of a hyphenated word is capitalised, capitalise every part:
"Post-Processing of Long-Term Records". A project that uses sentence case for headings
throughout may do so, provided it is consistent (R13).

**R47. Avoid all caps. (NASA 3.12)** The one use permitted is the title inside a blockquoted
`NOTE`, `CAUTION`, or `WARNING` block. Such a block is justified only where it prevents
misinterpretation, rework, delay, or cost. Any other aside belongs in the sentence or in its
own sentence.

**R48. Hyphenate a compound adjective before the noun. (NASA 3.9.3)** Write "a 10-point
inspection", "field-tested components", "mixed-layer depth". Never hyphenate an `-ly` adverb
with a participle, before or after the noun: "newly approved release".

**R49. Adjective compounds after the noun follow two different patterns. (NASA 3.9.3, Table
1)** Adjective plus noun ending in `-ed` stays hyphenated on both sides: "a low-pitched
sound", "the sound is low-pitched". Adjective plus participle is hyphenated before the noun,
but after it both forms occur: "supply is half consumed" is open, while "solution is
ready-made" stays hyphenated. Consult NASA Table 1 rather than applying a default. An
adjective ending in `-ly` plus a participle is hyphenated: "costly-sounding alternative".

**R50. Phrasal adjectives. (NASA 3.9.3, Table 1)** Hyphenate before the noun: "off-the-shelf
component", "in-house design". After the noun there is no uniform pattern: "component is
off-the-shelf" and "design was in-house" stay hyphenated, while "delivery is on time" and
"information is up to date" open up. Consult NASA Table 1.

**R51. Prefixes and suffixes. (NASA 3.9.4)** Close up a prefix or suffix by default. That
covers a prefix ending in a consonant, a vowel-ending prefix before a different letter, and
any suffix. The one exception is a join that puts the same letter three times in a row: write
`shell-less`, not `shellless`.

Hyphenate in three cases:

- A prefix ending in `a`, `i`, or `o` before the same letter: `co-owner`.
- A prefix on an already-hyphenated phrase: `non-load-bearing`.
- A prefix or suffix on a proper noun: `NASA-wide`.

Established exceptions: `cooperate`, `coordinate`, `de-emphasize`, `de-energize`,
`de-escalate`.

**R52. Use a suspending hyphen only where the base word clearly applies to every item. (NASA
3.9.5)** Write "short- and long-term objectives", "a 5- to 10-step procedure".

## 9. Cross-references, figures, and tables

**R53. Cross-reference by a name the reader can act on. (NASA 3.22.1)** In Markdown, use a
link and check that it resolves in the rendered output. In a docstring or a comment, where a
link usually cannot be followed, name the target exactly enough to search for it: the module,
the function, the file, or the section title. Write "see `merge_fine_coarse` in
`shoreclass/grid.py`", not "see the merge function above".

**R54. Refer to a figure or table by label and number. (NASA 3.22.1.d)** Write "as shown in
Table 2", never "the table below". Introduce each figure and table before it appears, and
place it immediately after the paragraph that introduces it.

**R55. Caption format. (NASA 3.17, 3.18)** A figure caption goes below the figure and a table
caption above the table. Separate number from title with a period and a space, set the title
in title case as a noun phrase, and use no end punctuation. Where titles need more text, write
every title as a full sentence in sentence case, with one structure throughout.

**R56. Table conventions. (NASA 3.18)** A table needs multiple columns; if the content does
not, use a list. Put a column's common unit in parentheses at the end of the column head, as
in `Depth (m)`. Show the same number of decimal places down a column. Do not repeat the table
title in the top row. Parallel construction applies to table content.

**R57. Do not republish another document's content. (NASA 3.22.2)** Cite a source rather than
copying it. Short quotations and paraphrases are fine. Copying a table, a parameter list, or a
paragraph is not, because the copy goes stale and the original does not. An exception applies
where the source is genuinely hard to reach, which material on the internet is not.

**R58. Point into a source specifically. (NASA 3.22.2.2)** Name the source first, then the
location inside it. The name is whatever identifies it: a title, a standard number, a URL, a
DOI, an RFC number, or a repository and path. Write "RFC 7523, section 2.1", "NumPy docs,
`einsum`", or "KSC-DF-107, Table 2". If the sentence continues, set the location off with a
comma.

**R59. Identify a cited source well enough to find it again. (NASA 3.22.2.1)** Give whatever
makes the source unambiguous and stable: author and year for a paper, a DOI or URL for
anything online, a standard or specification number, a commit or tag for code. Give a version
or revision only where the claim depends on it, such as a specification, an API, or a data
release. Do not pad a citation with fields the reader cannot use.

**R60. Keep citation style consistent, and put the reference next to the claim. (NASA
3.22.2.4)** Use one citation form throughout a document. Where a sentence carries both a
borrowed fact and your own finding, put the reference immediately after the borrowed part, not
at the end of the sentence, so the reader can tell which is which. Keep full reference data in
one place, such as a references section or a bibliography file, and link to it.

## 10. Docstrings and comments

**R61. Sections 1 to 8 apply in full to docstrings and long comments.** The sentence cap (R6),
one claim per sentence (R14), complete sentences (R9), the stoplist (R25), notation (R11), and
the serial comma (R32) are checked the same way in a docstring as in a Markdown file.

Section 9 mostly does not apply. A docstring has no figures, no captions, and no numbered
sections, so R54 to R60 apply only where the docstring genuinely cites an external source.
Title case (R46) does not apply to docstrings at all.

**R62. A docstring summary is one indicative sentence on the first line. (NASA 3.3)** Write
"Returns the parsed configuration." Do not write a fragment ("Config parser") and do not write
a command ("Parse the config"), unless the project's convention is imperative summaries, in
which case use that form everywhere (R13).

**R63. A docstring does not paraphrase the signature.** Naming a parameter is fine and often
necessary, but restating the signature is not. Ask what the sentence adds beyond the names and
types already visible. Spend the space on the contract: units, valid ranges, error behaviour,
side effects, and the meaning of the return value.

- "Takes a path and a radius and returns a dataframe." → "Returns one row per input feature, with distances in metres. Raises `FileNotFoundError` if the path does not exist."
- Fine as written: "Integrates over `depth_range` and returns the column total." The parameter is named because the sentence says what happens to it.

**R64. Parameter and return descriptions are parallel phrases. (NASA 3.11.1)** All noun
phrases, or all sentences, throughout one docstring and, ideally, one module.

**R65. A comment gives the reason, not a paraphrase of the code.** Does the comment restate
what the next line plainly does? Delete it. A comment earns its place when it records why the
code is written this way: a constraint, a measured result, a rejected alternative, or an
external quirk.

- "# loop over the segments" → nothing; the loop says this.
- "# Index the small polygons, not the large ones: a tree over the large polygons degenerates to an exact test against a continent-sized geometry on every query."

**R66. A comment names the mechanism, not a verdict on it.** Does the comment contain a
stoplist word from R25 or an all-caps label? Write "Known limitation: the fallback assumes a
single time zone", not "KNOWN LIMITATION" or "this is a hack".

**R67. Keep a long comment in prose, not in telegraphic fragments.** A block comment over
three lines follows R9. Short trailing comments on a single line are exempt.

**R68. Spell identifiers in prose exactly as the code spells them. (NASA 3.2.c)** This covers
parameters, column names, CLI flags, environment variables, and file paths. Put them in
backticks in Markdown.

---

## Consult the source when in doubt

These NASA sections are not reproduced here, because they come up rarely. Look them up in
KSC-DF-107 when a case arises:

- Compound nouns and process nouns (3.9.1), compound verbs (3.9.2).
- Abbreviation callout exceptions (3.5.3), element and compound symbols (3.5.1.d), articles before abbreviations (3.5.6).
- Units and temperature (3.16.2), fractions (3.16.3), money (3.16.5), display equations (3.16.7), dates (3.16.8), ordinals (3.16.9).
- Definitions and glossaries (3.19), warnings and cautions (3.20), proprietary names (3.13).

Three groups of NASA rules are deliberately excluded. Typesetting rules do not survive
Markdown, because the author controls neither reflow nor the renderer: nonbreaking spaces, line
breaking of addresses, bullet glyphs, enumerator patterns, page references, and print colour.
Interface rules (3.21) apply only to a project with a graphical interface. Institutional rules,
such as NASA's own capitalisation conventions (3.12.1.d) and agreement with engineering
drawings (3.2.b), apply only inside that institution.

## Reviewer checklist

Every item is a yes/no.

1. Is every sentence 30 words or fewer, with at most one subordinate clause? (R6, R7)
2. Does any sentence carry two or more em-dash constructions? (R8)
3. Does every paragraph and table cell use complete sentences, apart from a list introduction? (R9)
4. Does any sentence pair a number with a verdict on that number? (R15)
5. Does any sentence contain a framing phrase or a stoplist word? (R16, R21, R25)
6. Does every heading name its subject, and are sibling headings parallel? (R12, R13)
7. Is bold used anywhere except a run-in label or a column header? (R19)
8. Does every descriptive sentence name an agent and use the indicative? (R1, R3)
9. Does every demonstrative pronoun have a noun antecedent? (R5)
10. Does any noun stack run past three nouns? (R10)
11. Is every symbol in running prose either standard or defined at first use? (R11)
12. Does every concept keep one name throughout? (R23)
13. Does every series of three or more items carry a serial comma? (R32)
14. Are all list items and all run-in labels parallel? (R27, R28, R29)
15. Does every cross-reference name a target the reader can act on? (R53)
16. Does every docstring summary state what the signature does not? (R62, R63)
17. Does every comment give a reason rather than paraphrase the code? (R65)
18. Did any rewrite grow by more than about a third? (R20)
