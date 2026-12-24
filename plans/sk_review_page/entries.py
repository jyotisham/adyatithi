"""Find an adyatithi entry (Markdown, `content` branch) and read what a review item needs.

    from entries import find_entry
    rel, existing, refkey = find_entry(root, "karavIra-vratam")

existing: the entry's `## Shlokas` text as jyotisha reads it (two-space line breaks removed).
refkey: "references_primary" if the entry has primary references, else "references_secondary"
(the same rule apply_decisions.py uses).
"""
import glob, os, re, tomllib
from apply_decisions import FM_RE, split_body, find, plain_shlokas

_index = {}


def _scan(root):
    if root in _index:
        return _index[root]
    idx = {}
    for p in glob.glob(os.path.join(root, '**', '*.md'), recursive=True):
        if os.path.basename(p) == '_index.md' or '/.' in p:
            continue
        txt = open(p, encoding='utf-8').read()
        m = FM_RE.match(txt)
        if not m:
            continue
        try:
            fm = tomllib.loads(m.group(1))
        except Exception:
            continue
        if fm.get('jsonClass') == 'HinduCalendarEvent' and fm.get('id'):
            idx.setdefault(fm['id'], []).append(p)
    _index[root] = idx
    return idx


def find_entry(root, eid):
    paths = _scan(root).get(eid)
    if not paths:
        raise SystemExit('no entry with id ' + eid)
    if len(paths) > 1:
        raise SystemExit('id %s is in more than one file: %s' % (eid, paths))
    p = paths[0]
    txt = open(p, encoding='utf-8').read()
    _, secs = split_body(txt[FM_RE.match(txt).end():])
    sh = find(secs, 'Shlokas')
    refs = find(secs, 'References')
    primary = bool(refs) and (bool(re.search(r'(?m)^### Primary[ \t]*$', refs[1]))
                              or not re.search(r'(?m)^### ', refs[1]))
    return (os.path.relpath(p, root), plain_shlokas(sh[1]) if sh else '',
            'references_primary' if primary else 'references_secondary')
