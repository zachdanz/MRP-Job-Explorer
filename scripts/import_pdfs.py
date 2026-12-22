"""Import a round that was delivered as PDFs (compendium + JOs printed from Inspira).

    python scripts/import_pdfs.py round2

Needs the `pdftotext` command (poppler-utils). Run once per round; the outputs are committed:
- data/<round>/compendium.csv            from the compendium PDF. That PDF has no job network / job family columns,
                                         so they are taken from an earlier round's compendium by MJO number (blank
                                         if the post is new).
- data/<round>/raw/YPP_Mobility_Job_Opening.txt
                                         the JOs, converted to the same text format as a copy-paste from Inspira,
                                         separated by '===' lines, so scripts/parse_jos.py and the "paste a missing
                                         JO" workflow work exactly as in round 1.

Printed JOs differ from copied ones: label and value share a line ("Level P2"), paragraphs are hard-wrapped at the
page width, the language table has one cell per line, and every page carries the browser's date, title, URL and
page number. All of that is undone here.
"""
import csv
import glob
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data')

# Browser print furniture repeated on every page.
NOISE = [re.compile(p) for p in (r'^\d{1,2}/\d{1,2}/\d{2}, \d{1,2}:\d{2} [AP]M$', r'^Position Information$',
                                  r'^https?://inspira', r'^\d+/\d+$')]
SECTIONS = {'Org. Setting and Reporting', 'Responsibilities', 'Competencies', 'Eligibility & Suitability Req',
            'Career Development', 'YPP Conditions', 'Languages', 'Required Languages', 'Desirable Languages',
            'Global Dynamic Adaptable Workforce'}
WRAP_AT = 95  # a printed line at least this long that doesn't end a sentence was wrapped by the page width


def pdf_text(path, layout=False):
    args = ['pdftotext'] + (['-layout'] if layout else []) + [path, '-']
    return subprocess.run(args, capture_output=True, text=True, check=True).stdout


def unwrap(lines):
    """Join lines that the page width broke in two; keep real line breaks (list items, paragraphs)."""
    out = []
    for line in lines:
        if out and out[-1] and line and out[-1] not in SECTIONS and line not in SECTIONS:
            prev = out[-1]
            wrapped = len(prev) >= WRAP_AT and not prev.endswith(('.', ';', ':'))
            if wrapped or (line[0].islower() and not prev.endswith(('.', ';', ':'))):
                out[-1] = prev + ' ' + line
                continue
        out.append(line)
    return out


def letters(s):
    return re.sub(r'[^a-z]', '', s.lower())


def is_subsequence(small, big):
    it = iter(big)
    return all(c in it for c in small)


def is_cell(line):
    """Language-table cells are short and legitimately repeat; never treat them as print artefacts."""
    return bool(re.match(r'^(UN Level [IV]+|Language|Reading|Writing|Listening|Speaking|[A-Z][a-z]+( \([A-Za-z]+\))?)$', line))


def join_pages(block):
    """Remove the print artefacts at each page break and return the block's lines.

    When the browser printed a JO, the line cut by the page edge appears twice: clipped at the bottom of one page
    (complete but without small punctuation such as hyphens, or only as letter fragments like "d ith diffi lt"),
    then complete at the top of the next. Stray fragments such as a lone "g" can also appear next to the
    page header. We keep the complete copy and drop the rest."""
    pages = []
    for page in block.split('\f'):
        lines = [l.rstrip() for l in page.split('\n')]
        pages.append([l for l in lines if l.strip() and not any(p.match(l.strip()) for p in NOISE)])
    for k in range(len(pages) - 1):
        cur, nxt = pages[k], pages[k + 1]
        # lone fragments at the top of the next page (e.g. "g")
        while nxt and len(nxt[0].strip()) <= 2 and not is_cell(nxt[0].strip()):
            nxt.pop(0)
        if not nxt:
            continue
        first = letters(nxt[0])
        # clipped duplicate(s) of the next page's first line at the bottom of this page
        while cur:
            last = cur[-1].strip()
            l = letters(last)
            if is_cell(last) or not l:
                break
            words = last.split()
            full_dup = l == first or (len(l) >= 15 and first.startswith(l))
            # fragments: no punctuation at all, and only very short pieces ("f", "d ith diffi lt", "T k")
            fragment = (not re.search(r'[^\w\s]', last) and len(last) <= 40
                        and sum(len(w) for w in words) / len(words) <= 3.5 and is_subsequence(l, first))
            if full_dup or fragment:
                cur.pop()
            else:
                break
    return [l for page in pages for l in page]


def convert_block(block):
    """One printed JO -> Inspira copy-paste layout (labels on their own lines, as parse_jos.py expects)."""
    lines = join_pages(block)
    head = {}
    for label in ('Job Code Title', 'Level', 'Department', 'Duty Station Code', 'YPP Exercise', 'Mobility Job Opening'):
        for l in lines:
            if l.startswith(label + ' '):
                head[label] = l[len(label) + 1:].strip()
                break
    start = lines.index('Global Dynamic Adaptable Workforce')
    body = [l.strip() for l in lines[start + 1:]]

    # Language tables: header cells then 5 cells per row, one per line -> tab-separated rows.
    out_body, i = [], 0
    while i < len(body):
        out_body.append(body[i])
        if body[i] in ('Required Languages', 'Desirable Languages'):
            cells = []
            j = i + 1
            while j < len(body) and body[j] not in SECTIONS:
                if body[j]:
                    cells.append(body[j])
                j += 1
            rows = [cells[k:k + 5] for k in range(0, len(cells) - len(cells) % 5, 5)]
            out_body += ['\t'.join(r) for r in rows]
            i = j
            continue
        i += 1
    # Drop blank lines, then rejoin wrapped lines; a blank line before each section header keeps it readable.
    text_lines = unwrap([l for l in out_body if l])
    final = []
    for l in text_lines:
        if l in SECTIONS and final:
            final.append('')
        final.append(l)
    header = ['YPP Mobility Job Opening', 'Job Code Title', head.get('Job Code Title', ''), 'Level', head.get('Level', ''),
              head.get('Department', ''), 'Department', head.get('Duty Station Code', ''), 'Duty Station Code',
              'YPP Exercise', head.get('YPP Exercise', ''), 'Mobility Job Opening', head.get('Mobility Job Opening', ''),
              'Global Dynamic Adaptable Workforce']
    return '\n'.join(header + final), head.get('Mobility Job Opening')


def earlier_copies(this_round_dir):
    """MJO -> JO text copied from Inspira in an earlier round (data/<round>/raw/jos/<MJO>.txt)."""
    out = {}
    for path in sorted(glob.glob(os.path.join(DATA, '*', 'raw', 'jos', '*.txt'))):
        if not path.startswith(this_round_dir):
            out[os.path.basename(path)[:-4]] = open(path, encoding='utf-8').read().strip('\n')
    return out


def body_letters(jo_text):
    """Letters of everything after the header, for comparing a printed and a copied JO."""
    i = jo_text.find('Global Dynamic Adaptable Workforce')
    lines = [l.strip() for l in jo_text[i:].split('\n') if l.strip()]
    while lines and lines[-1] in ('Education', 'Career Development', 'YPP Conditions', 'Desirable Languages'):
        lines.pop()  # Inspira sometimes ends a copied JO with an empty heading
    return letters(' '.join(lines))


def import_jos(pdf, out_path, round_dir):
    """Convert the printed JOs. Where an earlier round has the same JO copied from Inspira (identical letters, so
    the only differences are print artefacts), use that copy: it keeps the punctuation that printing can lose at
    page breaks. Returns (count, reused MJOs, list of (MJO, note) for JOs taken from the PDF)."""
    text = pdf_text(pdf)
    blocks = re.split(r'(?=^Position Information\s*\n\s*YPP Mobility Job Opening)', text, flags=re.M)
    copies = earlier_copies(round_dir)
    converted, reused, from_pdf = [], [], []
    for b in blocks:
        if 'Global Dynamic Adaptable Workforce' not in b:
            continue
        jo, mjo = convert_block(b)
        old = copies.get(mjo)
        if old and body_letters(old) == body_letters(jo):
            converted.append(old)
            reused.append(mjo)
            continue
        converted.append(jo)
        from_pdf.append((mjo, 'no earlier copy' if not old else 'differs from the earlier copy: check it'))
    open(out_path, 'w', encoding='utf-8').write('\n===\n'.join(converted) + '\n')
    return len(converted), reused, from_pdf


def import_compendium(pdf, out_path, earlier):
    """Rows like '  1.  215418  Associate Human Resources Officer   ECA   Addis Ababa' (titles may wrap)."""
    text = pdf_text(pdf, layout=True)
    known = {}
    for path in earlier:  # job network / family from earlier rounds, by MJO number
        for r in csv.DictReader(open(path, encoding='utf-8')):
            known[r['mjo_number']] = r
    rows = []
    for line in text.split('\n'):
        m = re.match(r'^\s*\d+\.\s+(\d{6})\s+(.+?)\s{2,}(\S+)\s{2,}(.+?)\s*$', line)
        if m:
            rows.append(dict(mjo_number=m.group(1), title_compendium=m.group(2), entity=m.group(3),
                             duty_station=m.group(4)))
        elif rows and line.strip() and re.match(r'^\s{10,}\S', line) and not re.search(r'\s{2,}\S+\s{2,}', line.strip()):
            rows[-1]['title_compendium'] += ' ' + line.strip()  # wrapped title
    with open(out_path, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, ['mjo_number', 'duty_station', 'entity', 'level', 'title_compendium', 'job_network',
                               'job_family'])
        w.writeheader()
        for r in rows:
            k = known.get(r['mjo_number'], {})
            w.writerow(dict(r, level='P2', job_network=k.get('job_network', ''), job_family=k.get('job_family', '')))
    return rows, [r['mjo_number'] for r in rows if r['mjo_number'] not in known]


def main(round_key):
    d = os.path.join(DATA, round_key)
    raw = os.path.join(d, 'raw')
    comp_pdf = [p for p in glob.glob(os.path.join(raw, '*.pdf')) if 'compendium' in p.lower()]
    jo_pdf = [p for p in glob.glob(os.path.join(raw, '*.pdf')) if 'compendium' not in p.lower()]
    earlier = [p for p in glob.glob(os.path.join(DATA, '*', 'compendium.csv')) if not p.startswith(d)]
    rows, new = import_compendium(comp_pdf[0], os.path.join(d, 'compendium.csv'), earlier)
    print(f'compendium: {len(rows)} posts; not in an earlier round (no network/family): {new or "none"}')
    n, reused, from_pdf = import_jos(jo_pdf[0], os.path.join(raw, 'YPP_Mobility_Job_Opening.txt'), d)
    print(f'JOs: {n} -> {os.path.relpath(os.path.join(raw, "YPP_Mobility_Job_Opening.txt"), ROOT)}')
    print(f'  {len(reused)} identical to an earlier round, so the cleaner Inspira copy was used')
    for mjo, note in from_pdf:
        print(f'  {mjo}: converted from the PDF ({note})')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'round2')
