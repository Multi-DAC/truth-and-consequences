#!/usr/bin/env python3
"""Generate the works-cited list from the endnotes, and PRINT ITS OWN RECALL GAP.

WHY THIS IS A TOOL AND NOT A HAND-KEPT PAGE.  A bibliography typed once is a
stamp: it is accurate on the day it is typed and it rots at exactly the rate
the notes are repaired, without changing appearance.  This book spends a
volume arguing that a gauge which fails on its own beats a mark that
remembers, and its own back matter is not exempt.  Re-run this and the page
is current; do not hand-edit `book/Z-02-works-cited.md`.

⛔ THE LIMIT, PRINTED INTO THE ARTIFACT ITSELF RATHER THAN LEFT IN THIS
DOCSTRING.  The extractor is deliberately STRICT: it takes only what it can
parse with confidence, and it COUNTS the note blocks that plainly carry a
citation (a four-digit year) and yielded nothing.  That count is the recall
gap, and it goes on the page.  A works-cited list that silently dropped a
third of its sources would be the exact object this book exists to diagnose --
a partial result wearing the authority of a complete one.

usage:  python tools/bibliography.py [--check]
        --check  exits 1 if the generated page differs from the one on disk
        exits 2 if a line of book/docs/works-cited-supplement.md (the hand-kept
        entries, marked ‡ and counted on the page) no longer matches its endnote
        or duplicates what the extractor already yields.
proof:  python tools/works_cited_nothing_lost.py   (every entry of the page at
        737fb81 is on this page, or is named as dropped with its reason)
"""
from __future__ import annotations

import collections
import os
import re
import sys
import glob
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BOOK = os.path.join(ROOT, "book")
OUT = os.path.join(BOOK, "Z-02-works-cited.md")

NOTE_BLOCK = re.compile(r"^\[\^[^\]]+\]:(.*?)(?=^\[\^|\Z)", re.S | re.M)
YEAR = re.compile(r"\b(1[4-9]\d\d|20[0-2]\d)\b")

# A citation, strictly: an italicised title followed within a short window by a
# parenthetical carrying a year. Anything that does not match this shape is NOT
# guessed at -- it is counted.
# ⛔ 2026-12-15 (F7): THIS IS MATCHED AT EACH ITALIC RUN, NOT SCANNED WITH finditer.
# The pattern used to open with an optional author phrase and run under `finditer`,
# whose matches do not overlap. A false candidate -- the CLOSING asterisk of one
# title paired with the OPENING asterisk of the next -- was rejected by the run test
# below, but only after `finditer` had consumed the text, so the real title inside
# the rejected span was never tried. Two citations were lost to it on the second
# edition: Ruska's *Tabula Smaragdina* (Heidelberg, 1926) behind *Corpus Hermeticum*
# (II.6), and Enoch in *Philosophical Review* 115 (2006) behind *shmagent* (VII.3).
# The author phrase was captured and never printed, so it is gone; the pattern is
# now tried once at every italic run, and a run is a title or it is not.
# ⛔ AND THE GAP MAY NOT CROSS ANOTHER ITALIC RUN. `[^.(\n]` admitted `*`, so a
# title could reach past the next title and take ITS year: the first edition's
# "the analysis of *Angst* in *Being and Time* (1927)" printed a work called *Angst*,
# "*Mystical Theology*; Nicholas of Cusa, *De docta ignorantia* (1440)" dated
# Dionysius to 1440, and the run-anchored scan above would have added *Ungrund* and
# *Ultimate concern*. A parenthesis after a second italic run belongs to that run.
CITE = re.compile(
    r"\*(?P<title>[^*\n]{4,110}?)\*"
    r"[^.(\n*]{0,60}?"
    r"\((?P<imprint>[^()]{0,110}?(?P<year>1[4-9]\d\d|20[0-2]\d)[^()]{0,20}?)\)"
)

# Fragments that mean the italics were emphasis, not a title.
NOT_A_TITLE = re.compile(
    r"[.;:!?]\s|\bthe\b.*\bis\b|^\W|\b(?:and|but|because|which|that|this|it|we|our|its)\b",
    re.I,
)
SENTENCEY = re.compile(r"\b(?:is|are|was|were|does|do|has|have|not|never|would|should)\b", re.I)


def tidy(s: str) -> str:
    s = unicodedata.normalize("NFC", " ".join(s.split()))
    return s.strip(" ,;:—-")


# A locus is not a title. These are the shapes that survived the first pass and
# were caught by reading the generated page rather than by the filter -- kept as
# named cases so a later reader can see what the strictness is actually for.
LOCUS = re.compile(r"^(?:Gate|Book|Chapter|Chap\.|Part|Vol\.?|Volume|Canto|Lecture)\b", re.I)
TRUNCATED = re.compile(r"[,;]\s*[\"“”']?$|^[\"“”']?\s*[a-z]")

# ⚠ NOT a rejection list — a DOUBT list. These shapes pass every structural test
# and are still, on inspection, an author's surname standing where a title goes,
# or a piece of the note's running prose that happened to be italicised beside a
# year. Dropping them silently would improve this page's appearance and conceal a
# real limit of the instrument, so they are MARKED instead.
# [[feedback_partial_delivery_beats_no_gauge]]
# ⛔ THE SINGLE-WORD RULE WAS TRIED AND REMOVED, AND THE REASON IS THE POINT.
# Flagging every one-word title caught the two real author-as-title cases and
# ALSO flagged Aion, Angst, Ethics, Counterfactuals, Inquiry, Elite, Nature,
# Science, Neuron, Noûs and PNAS -- 15 false alarms against 2 catches. A flag
# that is wrong seven times out of nine is not a conservative gauge, it is
# noise, and a reader learns within a page to skip it. The discrimination is
# not mechanically available here, so the miss is DECLARED on the page instead
# of being papered over with an alarm nobody will read.
# [[feedback_filter_precision_eats_recall]] · [[feedback_true_signal_inside_the_noise_band]]
# ⚠ DAY 205: THE DECLARED BLIND SPOT HAD MOVED AND THE DECLARATION HAD NOT.
# Every pattern above this line was written against a specimen that existed on the
# day it was written. The residual the page declares — "a one-word title and a bare
# surname are the same shape" — describes a rule that was REMOVED, and the page has
# been standing behind it since. Regenerating today introduces
# `"January 10, 2013, a review of Koch's" (Cambridge, MA: MIT Press, 2012)`: NINE
# words, so the declared limit does not cover it, and none of the instance patterns
# above reach it either. It would have shipped unflagged, on a page whose header is
# this book's best statement of exactly that mechanism.
# So the additions below name SHAPES rather than specimens — the three ways a span
# announces it is a piece of the note's prose and not a title:
#   · it opens with a date (a title almost never does; a note's citation often does)
#   · it ends in a possessive (`Koch's` — the title belongs to whatever came next)
#   · it carries a reviewing/quoting connective in mid-prose voice
# ⛔ THE ONE-WORD CASE IS STILL NOT CAUGHT AND IS STILL DECLARED, not because it is
# unimportant but because it was measured: flagging every single-word entry caught
# two real cases against fifteen false alarms (`Aion`, `Angst`, `Ethics`, `Nature`).
# The residual is real; what changed is that the page now declares the residual it
# actually has instead of the one a deleted rule used to leave.
MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
DOUBTFUL = re.compile(
    r"(?:'s translation)|(?:reprinted in)"        # a fragment of the note's prose
    r"|(?:, onset)|(?:^The \w+ books)"
    r"|(?:\btranslated by\b.*\bin\b)"             # two works merged into one match
    rf"|(?:^(?:{MONTHS})\b)|(?:^\d{{1,2}}\s+(?:{MONTHS})\b)|(?:^(?:19|20)\d{{2}}\b)"
    r"|(?:['’]s$)"                                # ends on a possessive: the title is elsewhere
    r"|(?:\ba review of\b)|(?:\bquoted in\b)|(?:\bcited in\b)|(?:\bas reported\b)",
    re.I,
)


def plausible_title(t: str) -> bool:
    """Reject emphasis-italics. Errs toward REJECTING, so the gap is visible."""
    if len(t) < 4 or len(t) > 110:
        return False
    if SENTENCEY.search(t):
        return False
    if LOCUS.match(t) or TRUNCATED.search(t):
        return False
    if t.count(",") > 3:
        return False
    if not re.match(r"[A-Z\"“'‘(]", t):
        return False
    # A title is mostly capitalised words or a foreign-language phrase.
    words = [w for w in re.findall(r"[A-Za-zÀ-ÿ']+", t) if len(w) > 2]
    if not words:
        return False
    caps = sum(1 for w in words if w[0].isupper())
    return caps / len(words) >= 0.45


def harvest() -> tuple[dict, int, int, dict]:
    """(entries, blocks_with_year, blocks_yielding, unparsed) — `unparsed` maps each
    chapter label to the flattened note blocks that carry a year and yielded nothing,
    so a hand-kept entry can be credited to the gap it actually closes."""
    entries: dict[tuple[str, str], set[str]] = {}
    unparsed: dict[str, list[str]] = collections.defaultdict(list)
    blocks_with_year = 0
    blocks_yielding = 0
    for path in sorted(glob.glob(os.path.join(BOOK, "[IVC]*.md"))):
        chap = os.path.basename(path).split("-")[0:2]
        label = ".".join(chap).replace(".0", ".")
        text = open(path, encoding="utf-8").read()
        for block in NOTE_BLOCK.findall(text):
            flat = " ".join(block.split())
            if not YEAR.search(flat):
                continue
            blocks_with_year += 1
            got = False
            # ⛔ STRIP BOLD BEFORE MATCHING, AND THIS IS THE WHOLE OF SIX DEFECTS.
            # `CITE` pairs asterisks; `**` is two of them. A bold run therefore
            # leaves one unpaired asterisk which pairs with the OPENING asterisk of
            # the next real title, capturing the running prose between them and
            # discarding the title. Every entry this page has ever marked
            # machine-uncertain was that: `**...**, Tillich's reply to Einstein,
            # reprinted in *Theology of Culture*` yielded the prose, not the book.
            # The `DOUBTFUL` list below grew one pattern per casualty — six symptoms
            # of one cause, declared on the page as a limit of the instrument. It
            # was not a limit. It was an off-by-one in the asterisk parity.
            debold = flat.replace("**", "")
            # ⛔ AND THE SECOND MECHANISM, which the first fix leaves standing.
            # `CITE` requires a parenthetical year within 60 characters of the
            # title. When a REAL title fails that test — `*NYRB*, January 10,
            # 2013, a review of Koch's *Consciousness…* (MIT Press, 2012)` — the
            # scanner does not stop; it resumes mid-string and pairs the CLOSING
            # asterisk of one title with the OPENING asterisk of the next,
            # capturing the prose in the gap, which does sit beside a year. So a
            # match is only trusted if its span is an actual italic run.
            marks = [i for i, ch in enumerate(debold) if ch == "*"]
            runs = {(a + 1, b) for a, b in zip(marks[0::2], marks[1::2])}
            for start, end in sorted(runs):
                m = CITE.match(debold, start - 1)
                if not m or (m.start("title"), m.end("title")) != (start, end):
                    continue
                title = tidy(m.group("title"))
                if not plausible_title(title):
                    continue
                imprint = tidy(m.group("imprint"))
                entries.setdefault((title, imprint), set()).add(label)
                got = True
            if got:
                blocks_yielding += 1
            else:
                unparsed[label].append(flat)
    return entries, blocks_with_year, blocks_yielding, unparsed


# ⛔ 2026-12-15 (F7): THE HAND-KEPT SUPPLEMENT, AND WHY IT IS NOT A HAND-EDIT.
# Between 12-03 and 12-08 this page was edited by hand three times (the census
# renumbering, III.8, and a Herodotus entry), because some citations are real and
# the strict extractor will not take them: an essay title in quotation marks, a
# translator and series standing between a title and its imprint, one year written
# for two titles. A regeneration erased the hand entries, so the page could not be
# regenerated, so it went stale. Those entries now live one per line in SUPPLEMENT,
# each with its locus and its reason, and each is CHECKED at every run: some note
# in the named chapter must still carry the title and every year of the imprint, or
# the run stops. A line the extractor already yields also stops the run, so the
# supplement shrinks as the extractor improves and cannot quietly duplicate it.
SUPPLEMENT = os.path.join(BOOK, "docs", "works-cited-supplement.md")
SUPP_LINE = re.compile(
    r"^- \*(?P<title>[^*]+)\* \((?P<imprint>.+)\) — (?P<locus>[IVXC]+\.\d+) — why: (?P<why>\S.*)$")


class SupplementError(Exception):
    pass


def supplement(entries: dict, unparsed: dict) -> tuple[dict, set, int]:
    """(hand entries, their keys, gap blocks reached only by them). Raises on a stale line."""
    hand: dict[tuple[str, str], set[str]] = {}
    reached: set[tuple[str, int]] = set()
    if not os.path.exists(SUPPLEMENT):
        return hand, set(), 0
    chapters = {".".join(os.path.basename(p).split("-")[0:2]).replace(".0", "."): p
                for p in glob.glob(os.path.join(BOOK, "[IVC]*.md"))}
    for n, line in enumerate(open(SUPPLEMENT, encoding="utf-8").read().splitlines(), 1):
        if not line.startswith("- "):
            continue
        m = SUPP_LINE.match(line)
        if not m:
            raise SupplementError(f"supplement line {n} does not parse: {line[:80]}")
        title, imprint, locus = m.group("title"), m.group("imprint"), m.group("locus")
        if locus not in chapters:
            raise SupplementError(f"supplement line {n}: no chapter {locus}")
        years = YEAR.findall(imprint)
        text = open(chapters[locus], encoding="utf-8").read()
        blocks = [" ".join(b.split()) for b in NOTE_BLOCK.findall(text)]
        if not any(title in b and all(y in b for y in years) for b in blocks):
            raise SupplementError(
                f"supplement line {n}: no note in {locus} carries *{title}* with {years} — "
                "the endnote has changed; repair or remove the line")
        if locus in entries.get((title, imprint), set()):
            raise SupplementError(
                f"supplement line {n}: the extractor already yields *{title}* at {locus}; "
                "remove the line")
        hand.setdefault((title, imprint), set()).add(locus)
        for i, b in enumerate(unparsed.get(locus, [])):
            if title in b and all(y in b for y in years):
                reached.add((locus, i))
    return hand, set(hand), len(reached)


def collapse_key(title: str) -> str:
    """The title as a reader would recognise it: no subtitle, no case, no punctuation.

    ⚠ DAY 205. The page declared three limits and had a fourth. Six works were printed
    TWICE under variant strings — a subtitle present in one and absent in the other,
    `Pa.` against `PA`, a city present or absent — so `N entries` overstated distinct
    works, and it was the one figure on the page carrying no caveat. Two of them differ
    by nothing an eye would catch, which is why this is a function and not a sentence:
    a hand-written *six* would have been correct on the day it was typed and silently
    wrong at the next repair, which is the failure this page exists to argue about.
    """
    t = title.split(":")[0]
    t = re.sub(r"[^a-z0-9 ]", "", t.casefold()).strip()
    t = re.sub(r"^(?:the|a|an) ", "", t)
    return re.sub(r"\s+", " ", t)


def collapses(entries):
    """(one_work, serials) — titles printed more than once, split by a year heuristic.

    Same title, same year: one work under two strings. Same title, different years: a
    PERIODICAL whose name is standing where a volume's title goes — a different defect,
    declared beside this one rather than folded into it. ⛔ The split is a heuristic and
    misfiles at least one known case (a book and a 1993 review of it share a title), so
    the page states the total as well as the split.
    """
    groups = collections.defaultdict(list)
    for (title, imprint), chaps in entries.items():
        groups[collapse_key(title)].append((title, imprint))
    one_work, serials = [], []
    for key, rows in groups.items():
        if len(rows) < 2:
            continue
        years = {tuple(re.findall(r"\b(?:1[5-9]|20)\d{2}\b", imp)) for _, imp in rows}
        (serials if len(years) > 1 else one_work).append((key, rows))
    return one_work, serials


def _titles(groups) -> str:
    """The works a collapse group stands for, named from the output itself."""
    names = sorted({min(t for t, _ in rows) for _, rows in groups}, key=str.lower)
    return ", ".join(f"*{n}*" for n in names)


def render(entries, blocks_with_year, blocks_yielding, hand=None, hand_reached=0) -> str:
    # ⛔ 2026-12-15 (F7): EVERY FIGURE AND EVERY NAMED EXAMPLE BELOW IS COMPUTED FROM
    # THE OUTPUT, OR IT IS NOT PRINTED. The page used to say "*Silent Spring* ... now
    # in the list below" on a page without *Silent Spring* on it (the second edition
    # cut the note on 12-03), "`Pa.` against `PA`", "*Angst*", "this page used to mark
    # six" and "twenty-two works" — each true on the day it was typed and carried
    # forward by every regeneration since. A history of the instrument belongs in this
    # file's comments, where it is dated; the page says only what the page shows.
    # The hand edits of 12-03 (`eca5467`: no ⚠/✅ glyphs, "The list" for "The
    # extractor", the shorter residue paragraph) are ported here so that regenerating
    # keeps them; the OWED that edit added is discharged by the recount itself.
    hand = hand or {}
    merged: dict[tuple[str, str], set[str]] = {k: set(v) for k, v in entries.items()}
    for k, v in hand.items():
        merged.setdefault(k, set()).update(v)
    gap = blocks_with_year - blocks_yielding
    unreached = gap - hand_reached
    one_work, serials = collapses(merged)
    dup_extra = sum(len(rows) - 1 for _, rows in one_work)
    ser_extra = sum(len(rows) - 1 for _, rows in serials)
    pct = (100.0 * blocks_yielding / blocks_with_year) if blocks_with_year else 0.0
    n_hand = len(hand)
    lines = [
        "# BACK MATTER",
        "",
        "## WORKS CITED",
        "",
        # ⛔ DAY 205: THIS BLOCK WAS A PRINTED ITALIC LINE NAMING THIS FILE, AND SOMEBODY
        # FIXED THAT BY HAND ON THE PAGE. Clayton's D205 ruling took every file pointer out
        # of the shipped text; the repair was made in `Z-02-works-cited.md`, which is
        # GENERATED, and the generator was not told. Ported here, where regeneration
        # carries it instead of destroying it.
        "<!-- MAINTAINER, NOT PRINTED: generated from the endnotes; do not hand-edit this page,",
        "     regenerate it. A bibliography typed once is a stamp; it rots at exactly the rate",
        "     the notes are repaired and does not change appearance while it rots, which is the "
        "object",
        "     this book spends a volume diagnosing. The back matter is not exempt from the "
        "argument. -->",
        "",
    ]
    reach = (f" Of those, **{hand_reached}** {'is' if hand_reached == 1 else 'are'} reached by an "
             f"entry kept by hand (marked ‡ below), and **{unreached}** "
             f"{'is' if unreached == 1 else 'are'} not reached at all.") if hand_reached else ""
    lines += [
        f"**THIS LIST IS INCOMPLETE, AND HERE IS BY HOW MUCH.** Of **{blocks_with_year}** endnotes "
        f"carrying a datable citation, **{blocks_yielding}** ({pct:.0f}%) are parsed into entries "
        f"below and **{gap}** are not.{reach} The list is deliberately strict and refuses to "
        "guess: a citation given in running prose, split across a clause, or carried by a locus "
        "rather than an imprint is counted here and not rendered. **The endnote is the receipt; "
        "this page is an index to the receipts, and it says which ones it could not reach.** A "
        "works-cited list that silently dropped that share would be a partial result wearing the "
        "authority of a complete one.",
        "",
    ]
    if n_hand:
        lines += [
            f"**{n_hand} entr{'y' if n_hand == 1 else 'ies'} below {'is' if n_hand == 1 else 'are'} "
            "marked ‡: kept by hand, not parsed.** Each is a real citation in an endnote, given in "
            "a shape the list will not take without guessing, and each is checked against its "
            "endnote whenever this page is made: a hand entry whose endnote no longer carries its "
            "title and year stops the page from being made at all, rather than staying on it.",
            "",
        ]
    if one_work or serials:
        para = (f"**AND THE ENTRY COUNT OVERSTATES DISTINCT WORKS.** **{len(one_work)}** work"
                f"{'' if len(one_work) == 1 else 's'} below "
                f"{'is' if len(one_work) == 1 else 'are'} printed more than once under variant "
                f"strings, which is **{dup_extra}** entr{'y' if dup_extra == 1 else 'ies'} more "
                f"than there are works" + (f": {_titles(one_work)}." if one_work else "."))
        if serials:
            para += (f" A further **{ser_extra}** entr{'y is' if ser_extra == 1 else 'ies are'} "
                     f"the same name recurring against different years: {_titles(serials)}. A "
                     "periodical standing where a volume's title goes and a book beside a dated "
                     "review of it are the same shape to this rule, which is decided on the year "
                     "alone; the total above the split is the figure to trust.")
        para += (" The duplicates are left standing rather than merged, because choosing which "
                 "imprint is canonical is an editorial ruling and this page does not make those.")
        lines += [para, ""]
    lines += [
        "**Where this page and an endnote disagree, the endnote is right.**",
        "",
        "---",
        "",
    ]
    doubted = 0
    body = []
    for (title, imprint), chaps in sorted(merged.items(), key=lambda kv: kv[0][0].lower()):
        where = ", ".join(sorted(chaps))
        flag = ""
        if (title, imprint) in hand:
            flag = " ‡"
        elif DOUBTFUL.search(title):
            doubted += 1
            flag = (" ⚠ *(machine-uncertain: this may be an author or a fragment of the note's "
                    "prose rather than a title — check the endnote)*")
        body.append(f"- *{title}* ({imprint}) — {where}{flag}")
    if doubted:
        lines += [
            f"**{doubted} of the {len(merged)} entries below {'is' if doubted == 1 else 'are'} "
            "marked machine-uncertain.** The italicised span opens on a date, ends on a "
            "possessive, or carries a reviewing connective, which is the shape of the note's own "
            "prose rather than a title. They are marked rather than dropped, because dropping them "
            "would improve this page's appearance and hide a limit of the instrument.",
            "",
        ]
    lines += [
        "**An entry below may be an author or a periodical rather than a title.** A one-word "
        "title and a bare surname are the same shape, and so are a journal's name and a book's, "
        "and no rule separates them here.",
        "",
    ]
    lines.extend(body)
    lines.append("")
    lines.append(f"*{len(merged)} entries" + (f", {n_hand} kept by hand (‡)" if n_hand else "")
                 + (f", {doubted} machine-uncertain" if doubted else "") + ".*")
    lines.append("")
    lines.append(
        "*Every entry above is an address at which this book can be found wrong. That is what "
        "a citation is for: not a credential the book carries, but an exit it hands the "
        "reader on the way out.*"
    )
    return "\n".join(lines) + "\n"


def main() -> int:
    entries, bwy, by_, unparsed = harvest()
    try:
        hand, _, reached = supplement(entries, unparsed)
    except SupplementError as e:
        print(f"WORKS CITED NOT MADE — {e}")
        return 2
    page = render(entries, bwy, by_, hand, reached)
    n = len(set(entries) | set(hand))
    check = "--check" in sys.argv
    if check:
        cur = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        if cur != page:
            print("WORKS CITED IS STALE — re-run: python tools/bibliography.py")
            return 1
        print(f"works cited: current ({n} entries, {len(hand)} by hand, "
              f"{bwy - by_ - reached} notes unreached)")
        return 0
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(page)
    print(f"wrote {OUT}")
    print(f"  entries          : {n}  ({len(entries)} parsed, {len(hand)} by hand)")
    print(f"  notes with a year: {bwy}")
    print(f"  notes yielding   : {by_}")
    print(f"  reached by hand  : {reached}")
    print(f"  RECALL GAP       : {bwy - by_}  ({bwy - by_ - reached} unreached) "
          "<- printed into the page, not hidden here")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
