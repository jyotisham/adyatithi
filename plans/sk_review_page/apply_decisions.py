#!/usr/bin/env python3
"""Apply approved review decisions to adyatithi festival entries (Markdown, `content` branch).

    python3 apply_decisions.py items.json decisions /path/to/adyatithi-content-checkout

decisions: the saved decisions, either a folder of <doc>.json files (nested folders are
searched) or one file saved from the review page's database listing (a JSON list, or one
{"id": ..., "data": {...}} object per line). Only status
"approved" is applied; the reviewer's edited `after` / `ref` win over the drafted ones.
Prints what the reviewer changed.

Since 8 Dec 2026 each entry is `<id>.md`: TOML front matter between `+++` lines, then `##`
sections in the order Timing, Description (<lang>), Shlokas, References, Comments. Verses sit
under `## Shlokas`, one line per verse line, each ending in two spaces (a hard line break);
blank lines separate blocks. References are bullets under `## References` -> `### Primary` /
`### Secondary`. An item's `file` may still name the old `.toml` path; it is mapped to `.md`.

Rules applied here:
- shlokas are appended after a blank line; existing lines are never touched;
- the reference goes to `### Primary` if the entry has primary references, else to
  `### Secondary` (created if needed); `replace_ref` rewrites an existing SK reference instead;
  a reference already present is not added twice;
- a missing `## Shlokas` / `## References` section is created in its place in the order above.
"""
import difflib, glob, json, os, re, sys, tomllib

ORDER = ['Timing', 'Description', 'Shlokas', 'References', 'Comments']
FM_RE = re.compile(r'\A\+\+\+[ \t]*\n(.*?)\n\+\+\+[ \t]*\n', re.S)


def rank(heading):
    name = heading.split(' (')[0]
    return ORDER.index(name) if name in ORDER else len(ORDER)


def split_body(body):
    """-> (preamble, [[heading, text], ...]); text is everything after the heading line."""
    parts = re.split(r'(?m)^## (.+?)[ \t]*\n', body)
    pre, secs = parts[0], []
    for i in range(1, len(parts), 2):
        secs.append([parts[i].strip(), parts[i + 1]])
    return pre, secs


def join_body(pre, secs):
    out = pre
    for h, t in secs:
        out += '## ' + h + '\n' + t
    return out


def find(secs, name):
    for s in secs:
        if s[0] == name:
            return s
    return None


def insert_section(secs, heading, text):
    r = rank(heading)
    i = next((k for k, s in enumerate(secs) if rank(s[0]) > r), len(secs))
    if i > 0 and not secs[i - 1][1].endswith('\n\n'):
        secs[i - 1][1] = secs[i - 1][1].rstrip('\n') + '\n\n'
    secs.insert(i, [heading, text if (i == len(secs)) else text.rstrip('\n') + '\n\n'])


def md_lines(text):
    return '\n'.join((l.rstrip() + '  ') if l.strip() else '' for l in text.strip('\n').split('\n'))


def plain_shlokas(sec_text):
    """The verses as plain text (two-space breaks removed), as jyotisha reads them."""
    return '\n'.join(l.rstrip() for l in sec_text.strip('\n').split('\n'))


def add_shlokas(secs, sh):
    s = find(secs, 'Shlokas')
    block = md_lines(sh)
    if s:
        tail = '\n\n' if rank_next(secs, s) else '\n'
        s[1] = s[1].strip('\n') + '\n\n' + block + tail
    else:
        insert_section(secs, 'Shlokas', block + '\n')


def rank_next(secs, s):
    return secs.index(s) < len(secs) - 1


def add_ref(secs, ref, replace_ref=None):
    s = find(secs, 'References')
    if s and replace_ref and re.search(r'(?m)^- ' + re.escape(replace_ref) + r'[ \t]*$', s[1]):
        s[1] = re.sub(r'(?m)^- ' + re.escape(replace_ref) + r'[ \t]*$', '- ' + ref, s[1], count=1)
        return
    if s and re.search(r'(?m)^- ' + re.escape(ref) + r'[ \t]*$', s[1]):
        return
    if not s:
        insert_section(secs, 'References', '\n### Secondary\n- ' + ref + '\n')
        return
    body = s[1]
    has_sub = re.search(r'(?m)^### ', body)
    target = 'Primary' if (not has_sub or re.search(r'(?m)^### Primary[ \t]*$', body)) else 'Secondary'
    if not has_sub:  # bare bullets count as primary
        new = body.rstrip('\n') + '\n- ' + ref + '\n'
    else:
        sub = re.split(r'(?m)^(### .+?[ \t]*\n)', body)  # [pre, h, t, h, t ...]
        idx = next((i for i in range(1, len(sub), 2) if sub[i].strip() == '### ' + target), None)
        if idx is None:
            pre_secondary = sub[:]
            pre_secondary[-1] = pre_secondary[-1].rstrip('\n') + '\n\n'
            sub = pre_secondary + ['### Secondary\n', '- ' + ref + '\n']
        else:
            t = sub[idx + 1]
            stripped = t.rstrip('\n')
            trail = t[len(stripped):]
            sub[idx + 1] = stripped + '\n- ' + ref + (trail if len(trail) > 1 else '\n')
        new = ''.join(sub)
    if rank_next(secs, s) and not new.endswith('\n\n'):
        new = new.rstrip('\n') + '\n\n'
    s[1] = new


def apply_item(text, sh, ref, replace_ref=None):
    m = FM_RE.match(text)
    if not m:
        raise ValueError('no +++ front matter')
    fm, body = text[:m.end()], text[m.end():]
    pre, secs = split_body(body)
    if sh:
        add_shlokas(secs, sh)
    if ref:
        add_ref(secs, ref, replace_ref)
    return fm + join_body(pre, secs)


def check(text, path):
    m = FM_RE.match(text)
    tomllib.loads(m.group(1))
    pre, secs = split_body(text[m.end():])
    if pre.strip():
        raise ValueError(path + ': text before the first ## heading')
    ranks = [rank(h) for h, _ in secs]
    if ranks != sorted(ranks):
        raise ValueError(path + ': sections out of order: ' + ', '.join(h for h, _ in secs))
    if len({h for h, _ in secs}) != len(secs):
        raise ValueError(path + ': a section appears twice')


def load_decisions(src):
    """Yield (doc, fields) from a folder of <doc>.json files, or from one saved database
    listing: a JSON list, or one JSON object per line, each {"id": doc, "data": {...}}."""
    if os.path.isdir(src):
        for f in sorted(glob.glob(os.path.join(src, '**', '*.json'), recursive=True)):
            d = json.load(open(f))
            yield os.path.basename(f)[:-5], d.get('data', d)
        return
    raw = open(src, encoding='utf-8').read().strip()
    try:
        rows = json.loads(raw)
        rows = rows.get('docs', rows) if isinstance(rows, dict) else rows
    except json.JSONDecodeError:
        rows = [json.loads(l) for l in raw.splitlines() if l.strip().startswith('{')]
    for r in rows:
        yield r['id'], r.get('data', r)


def md_path(root, f):
    p = os.path.join(root, f)
    return p[:-5] + '.md' if p.endswith('.toml') else p


def main(items_f, dec_dir, root):
    items = {i['doc']: i for i in json.load(open(items_f))}
    for doc, d in load_decisions(dec_dir):
        it = items.get(doc)
        if not it:
            continue
        print(it['id'], d.get('status'))
        if d.get('status') != 'approved':
            continue
        sh = (d['after'] if d.get('after') is not None else it['after']).strip('\n')
        ref = d['ref'] if d.get('ref') is not None else it['ref']
        if sh != it['after'].strip('\n'):
            print('\n'.join('   ' + l for l in difflib.unified_diff(
                it['after'].split('\n'), sh.split('\n'), lineterm='', n=0)))
        if ref != it['ref']:
            print('   ref:', it['ref'], '->', ref)
        p = md_path(root, it['file'])
        s = apply_item(open(p, encoding='utf-8').read(), sh, ref, it.get('replace_ref'))
        check(s, p)  # fails loudly if the edit broke the file
        open(p, 'w', encoding='utf-8').write(s)


if __name__ == '__main__':
    main(*sys.argv[1:4])
