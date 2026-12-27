# MRP 2026 Explorer

An **unofficial**, searchable and filterable list of the mobility job openings (MJOs, all P2) in the
2026 YPP Managed Reassignment Programme. It was made by an MRP candidate for fellow candidates because Inspira
displays the posts badly.

| Round | Posts | Dates | Online | Offline file |
|---|---|---|---|---|
| **Second round (current)** | 38 | Expression-of-interest survey 18 Dec 2026 – 4 Jan 2027 (up to 10 positions, treated equally, not ranked). Hiring manager review 5–15 Jan, results by end of January 2027, moves staggered through 2027. | https://zachdanz.github.io/MRP-Job-Explorer/ | `dist/mrp-explorer.html` |
| First round (archived) | 108 | Applications 29 Oct – 8 Nov 2026 (closed) | https://zachdanz.github.io/MRP-Job-Explorer/round-1/ | `dist/mrp-explorer-round1.html` |

Each round is a separate page with its own notes, and every page links to the other one. All 38 second-round
posts were also in the first round. There is no post-sharing sheet for the second round yet, so for the 20
second-round posts that had post-holder entries in the first round, those entries are shown on the second-round
page too. They are marked **"From the first round"**, keep the confidence level they had then, and may be out of
date. Each second-round post's page also links to the same post in the archived first round.

> **Unofficial tool. Data may contain errors — always verify against the original JO on Inspira.**
> The build date is shown at the top right of the page, so you can tell which version you have.

---

## For colleagues

### What it is
One page per round that combines:
- the official **compendium** of that round,
- the **full JO text** of each post (second round: all 38; first round: 107 of 108),
- the crowd-sourced **post-sharing sheet**, where current post holders described their posts (clearly marked as
  unofficial). It was collected in the first round; the second-round page shows the entries for posts offered again.

### How to open it
**Online:** https://zachdanz.github.io/MRP-Job-Explorer/ (second round). The first round is at
https://zachdanz.github.io/MRP-Job-Explorer/round-1/. Neither needs a download.

**Offline:** Save the file (`mrp-explorer.html` for the second round) and **double-click it**. It opens in your browser. It needs no internet, login or installation,
and it makes no network requests. It works on a phone too.

### What you can do
- **Search** everything, including the JO text and post holders' descriptions. All words must match; use
  quotes for a phrase (`"social media"`). Press `/` to jump to the search box.
- **Filter** by duty station, entity, job network, job family, required language, full JO available,
  unofficial description, and your own tags. Combine filters freely; "Clear all" resets them.
- **Sort** by title, duty station, entity, job family, MJO number or your own ranking.
- **Open a post** to see the compendium info, the official JO sections, and the unofficial post-holder
  information (in a yellow, dashed box).
- **Overview** shows counts by duty station, entity, network, family and language. Click a bar to see those posts.
- **Not in compendium** lists posts people shared that don't match any compendium post.
- **Bookmark** a view: the address bar keeps your search, filters and sort. Your personal data is never put in the link.

### Badges
| Badge | Meaning |
|---|---|
| **Full JO** | The full job opening text is included. |
| **Full JO not yet added** | Only the compendium line is available so far. Check Inspira. |
| **French required** (etc.) | A language other than English is in the JO's *Required Languages* table. |
| **Unofficial: reported / matched manually / likely / possible (N) / none** | The best confidence level among the post-sharing entries that could describe this post. *N* is how many entries are attached to it. |

### Confidence levels (unofficial descriptions)
A post-sharing entry is **never** treated as certainly belonging to a post. Every link is labelled:

| Level | Meaning |
|---|---|
| **Reported by post holder** | The entry gives exactly one MJO number, and its entity and duty station agree with the compendium. |
| **Matched manually** | The maintainer linked it by hand after checking. This is still not an official confirmation. |
| **Likely match — unit matches JO** | No single MJO number was given, but the entry's unit/division matches where this JO says the post sits, better than any other candidate. |
| **Possible match (1 of N)** | The entry could describe any of N posts (several numbers given, or none, with entity + duty station + title fitting N posts). It is shown on each of them. |

The detail view always shows the **reason** for the label. If the post holder answered "Not participating" or
"Requesting deferral", you'll see: *"Post holder may not be participating; this post may not be in the
exercise."* Those entries are never labelled above "Possible". Several entries can point to the same post (e.g.
two people in the same unit), so even a single candidate is not proof.

### Your private notes
Shortlist (★), drag-to-rank, private notes, tags and "Not for me" hiding are stored **only in your own browser**
(localStorage). They are **never** written into the file and never sent anywhere. Nobody else can see them,
including whoever shares the file with you.

**Each round keeps its own notes.** A shortlist made on the first-round page stays there and does not
appear in the second round (and the other way round), even for posts in both rounds. On the second-round page
the Shortlist shows how many of the survey's 10 choices you have used and warns you if you have more than 10.
Your order there is only for you, because the survey treats your choices equally.

They are keyed by MJO number, so **they carry over to newer versions of the file**: save the new version
**in the same folder with the same file name** and open it in the same browser. (A different browser, a
private/incognito window, or clearing your browsing data will not have them.)

**Back them up:** go to **Shortlist → Export backup** to save a `.json` file. Use **Import backup** to restore it,
or to move your notes to another computer or browser. **Export shortlist (CSV)** gives you a spreadsheet of your
ranked shortlist (rank, MJO number, title, duty station, entity, tags, notes).

### Compare
Click "Compare" on 2 or 3 posts, then open the **Compare** tab to see them side by side, section by section.

---

## For the maintainer

### Folder layout
```
MRP-Job-Explorer/
  scripts/build.py            the one build command (builds every round)
  scripts/parse_jos.py        JO text parser (also runnable on its own: python scripts/parse_jos.py round2)
  scripts/import_pdfs.py      turns a round delivered as PDFs into compendium.csv + JO text (needs pdftotext)
  explorer/template.html      the explorer (HTML/CSS/vanilla JS); the build inserts the data into it
  data/<round>/               one folder per round: round1 (archived), round2 (current)
    compendium.csv            master list of the round's posts (never edited by the build)
    raw/YPP_Mobility_Job_Opening.txt   JO texts, separated by === lines
    raw/*.pdf                 the official documents the round came as
    raw/*Post_Sharing*.csv    the round's post-sharing sheet, if any (Windows-1252 CSV; gitignored)
    manual_matches.json       your match overrides
    posts.json, build_report.md, validation_report.md, jos_parsed.json   build outputs
    private/                  anonymous-id key and entry_key.md (gitignored)
  dist/mrp-explorer.html, dist/mrp-explorer-round1.html   the files to share
  docs/index.html, docs/round-1/index.html                 the same pages, published by GitHub Pages
```
The rounds are listed in `ROUNDS` at the top of `scripts/build.py`. That list holds each round's title, dates,
banner, output paths, the 10-choice limit, and the browser-storage key that keeps each round's notes separate.

The raw post-sharing CSVs and `private/` folders are **gitignored**, because they hold colleagues' names, emails
and WhatsApp numbers. Everything else is committed. Contributors' names and emails are **never published**:
entries carry anonymous ids, `private/entry_id_key.txt` is the secret key behind them, and `private/entry_key.md`
says whose entry each id is. Keep that folder: without its key, ids change.

**Carried-over entries.** A round with `previous` set shows the earlier round's unofficial entries on posts
offered again (same MJO number), marked with `from_round`. They are rebuilt from the earlier round's `posts.json`
on every build and keep their earlier confidence level. Fewer posts doesn't make a "possible" match more likely,
because the entry may describe a post that wasn't offered again. A note on the entry names any such post.

**First round is frozen.** Its sheet and key are no longer kept, so the build reuses the (anonymised)
unofficial information already in `data/round1/posts.json` instead of matching again. It leaves round 1's
`build_report.md` as it is. A round matches again only when its folder has a sheet.

### Add a round
1. Create `data/<round>/raw/` and put the compendium and JO PDFs in it (the compendium's file name must contain
   "compendium").
2. Run `python scripts/import_pdfs.py <round>`. It writes `compendium.csv`, taking job network and family from
   earlier rounds by MJO number (blank for new posts: fill them in by hand), and `raw/YPP_Mobility_Job_Opening.txt`.
   Printed JOs lose some punctuation at page breaks, so where an earlier round has the identical JO copied from
   Inspira, that copy is used. The script lists the JOs it took from the PDF: read those.
3. Add the round to the top of `ROUNDS` in `scripts/build.py`. Set the old round's `page`/`dist` to an archive
   path, `archived=True` and `max_choices=None`, and set `previous` on the new round. Keep each round's
   `storage` key unchanged once published, or people lose their notes.
4. Run `python scripts/build.py` and check `data/<round>/validation_report.md`.

### Build
```bash
python scripts/build.py
```
This needs Python 3.8+ and no packages. Run it from the repository folder (or from anywhere, since paths are
resolved relative to the script). Then read `data/<round>/build_report.md`: totals, ambiguous matches, every entry
with its candidates, posts not in the compendium, and parsing problems.

The build **refuses to write the explorer** if any WhatsApp number from the sheet would appear in it. Personal
data (stars, notes, rankings) lives only in each user's browser and can never be in the dist file.

### Online version (GitHub Pages)
The explorer is online at **https://zachdanz.github.io/MRP-Job-Explorer/** (current round) and `/round-1/`
(archive). GitHub Pages serves the `/docs` folder of the `main` branch. After a rebuild, commit and push `docs/` to
update the online version. It is public: anyone with the link can see it.

### Add a missing JO
1. Copy the full JO text from Inspira.
2. Paste it at the end of the round's `data/<round>/raw/YPP_Mobility_Job_Opening.txt`, separated from the previous JO by a line
   containing only `===`.
3. Run `python scripts/build.py`. Check that the report no longer lists it under "Posts without JO text".

Pasting the same JO twice is harmless; identical copies are kept once.

### Update the post-sharing sheet
1. Download the sheet again as CSV.
2. Put it in the round's `data/<round>/raw/`. Its file name must contain `Post_Sharing`. If there are several, the newest file is
   used, so delete old ones to avoid confusion.
3. Run `python scripts/build.py` and review "Ambiguous matches" in the report.

### Override a match
Edit `data/<round>/manual_matches.json`. Entry ids are anonymous codes like `E-3f9a1c`, listed in the build report.
Look up whose entry an id is in `data/<round>/private/entry_key.md` (on your computer only).
```json
{
  "matches":  { "E-3f9a1c": "215456", "E-0b72d4": ["215398", "215421"] },
  "no_match": [ "E-9c1e55" ]
}
```
Manual matches show as **"Matched manually"**, never as confirmed. Re-run the build afterwards.

### How matching works (build.py)
1. **Manual override** wins.
2. **One clean MJO number**, with entity and duty station agreeing with the compendium → *Reported by post holder*.
3. Otherwise, **candidates** are the listed numbers, or (if none) the compendium posts with the same entity
   and duty station and a matching title. Titles are normalized (case, Programme/Program, text in parentheses,
   truncation) and compared against both the JO title and the compendium title. A sheet entity like `DPPA` also
   matches `DPPA-DPO-SS`.
4. **Unit check**: the entry's UNIT/DIVISION words are compared with the sentences of each candidate's
   *Org. Setting* that say where the post sits. Only words that tell the candidates apart count. The best
   candidate(s) are kept and the rest are ruled out (listed in the reason). A single clear winner becomes
   *Likely*.
5. If a post at the same entity and duty station matches the unit clearly better but has a different title (the
   compendium, the JO and the sheet often disagree), it is added as *Possible*, with the reason shown.
6. Not participating / requesting deferral → capped at *Possible*, with a warning.
7. No candidates → **Shared posts not in the compendium**.

### Editing the explorer
Edit `explorer/template.html` (plain HTML/CSS/JS, commented by section) and re-run the build. The data goes in
where the template has `/*__DATA__*/null`.
