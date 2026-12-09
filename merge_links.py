#!/usr/bin/env python3
"""Merge newly generated coupang codes into data/coupang_links.json.

Usage: python3 merge_links.py            (merges data/gen_new.tsv, then archives it)
Input : data/gen_new.tsv  lines "slug<TAB>code" (code may be a full link.coupang.com URL)
"""
import json, os, datetime, urllib.parse

ROOT = os.path.dirname(os.path.abspath(__file__))
LINKS = os.path.join(ROOT, 'data', 'coupang_links.json')
NEW = os.path.join(ROOT, 'data', 'gen_new.tsv')
ARCHIVE = os.path.join(ROOT, 'data', 'gen_archive.tsv')
TSV = os.path.join(ROOT, 'data', 'coupang_codes.tsv')
QUEUE = os.path.join(ROOT, 'data', 'gen_queue.tsv')

queue = {}
if os.path.exists(QUEUE):
    for line in open(QUEUE, encoding='utf-8'):
        p = line.rstrip('\n').split('\t')
        if len(p) >= 3:
            queue[p[0]] = p[2]

d = json.load(open(LINKS, encoding='utf-8'))
links = d.setdefault('links', {})
targets = d.setdefault('targets', {})

added = updated = skipped = 0
rows = []
if os.path.exists(NEW):
    for line in open(NEW, encoding='utf-8'):
        line = line.strip()
        if not line:
            continue
        p = line.split('\t')
        if len(p) < 2:
            continue
        slug, code = p[0].strip(), p[1].strip()
        if code.startswith('http'):
            code = code.rstrip('/').split('/')[-1]
        if not slug or not code:
            skipped += 1
            continue
        if slug in links:
            if links[slug].endswith('/' + code):
                skipped += 1
                continue
            updated += 1
        else:
            added += 1
        links[slug] = 'https://link.coupang.com/a/' + code
        if slug in queue:
            targets[slug] = queue[slug]
        rows.append((slug, code))

d['linked'] = len(links)
d['generated_at'] = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(timespec='seconds')
json.dump(d, open(LINKS, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)

with open(TSV, 'a', encoding='utf-8') as f:
    for slug, code in rows:
        f.write(f'{slug}\t{code}\n')
with open(ARCHIVE, 'a', encoding='utf-8') as f:
    for slug, code in rows:
        f.write(f'{slug}\t{code}\n')
if os.path.exists(NEW):
    os.remove(NEW)

print(json.dumps({'ok': True, 'added': added, 'updated': updated, 'skipped': skipped,
                  'linked_total': len(links), 'total_live_models': d.get('total_live_models'),
                  'remaining': d.get('total_live_models', 0) - len(links)}, ensure_ascii=False))
