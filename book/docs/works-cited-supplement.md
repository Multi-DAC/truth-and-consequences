# Works cited: the hand-kept supplement

Read by `tools/bibliography.py` and merged into `book/Z-02-works-cited.md`, where each entry is marked ‡ and counted.
Not printed itself. One line per work and locus, in the form

    - *Title* (imprint) — LOCUS — why: the reason the extractor cannot take it

A line belongs here only when its endnote is a real citation in a shape the extractor will not parse without guessing.
The generator checks every line on every run: some endnote in LOCUS must still carry the title and every year in the
imprint, or the run stops; and a line the extractor already yields also stops the run. So this file cannot outlive its
endnotes, and it shrinks when the extractor learns a shape. Copy the imprint from the endnote; do not improve it here.

- *Histories* (London: William Heinemann; Cambridge, Mass.: Harvard University Press, 1938) — IV.1 — why: note 4 puts "translated by A. D. Godley, Loeb Classical Library, vol. 3" between the title and its imprint, more than the extractor's 60-character gap and containing full stops; the hand entry of 12-08 (695a907), moved here
- *Concerning the Archetypes, with Special Reference to the Anima Concept* (1936) — IV.10 — why: the second edition's note 1 gives this essay's title in quotation marks, and a quoted-title rule is not strict enough to adopt (in the same note it would list the section heading "On the Concept of the Archetype" as a work)
- *Psychological Aspects of the Mother Archetype* (1938 Eranos lecture as revised for *Von den Wurzeln des Bewusstseins*, Zurich, 1954) — IV.10 — why: a quoted essay title, and the parenthesis follows its section heading, not the title
- *On Some Hegelisms* (*Mind*, April 1882) — V.10 — why: a quoted essay title whose periodical sits inside the parenthesis, so no italic run is followed by a dated parenthesis
- *Mysterium Magnum* (1623) — II.1 — why: note 7 writes one year for two titles, "*Mysterium Magnum* and *Von der Gnadenwahl* (1623)"; the extractor gives a parenthesis only to the italic run directly before it
- *Psychology and Alchemy* (*Collected Works* 12, 1944) — V.7 — why: note 2 puts the series between the title and the year, "*Psychology and Alchemy*, *Collected Works* 12 (1944)", so the extractor dates the series, not the book
