#!/usr/bin/env python3
"""Verify link.coupang.com/a/<code> links resolve to the expected coupang search page with lptag=AF8120266.

Uses r.jina.ai to read the redirect target (link.coupang.com blocks this host with 403).
Usage: python3 verify_links.py [--limit N] [--all]
Writes data/verify_report.json and prints a summary.
"""
import json, os, sys, time, urllib.parse, urllib.request, datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(ROOT, 'data', 'coupang_links.json'), encoding='utf-8'))
links, targets = d['links'], d.get('targets', {})
report_path = os.path.join(ROOT, 'data', 'verify_report.json')
report = {}
if os.path.exists(report_path):
    report = json.load(open(report_path, encoding='utf-8'))

limit = None
if '--limit' in sys.argv:
    limit = int(sys.argv[sys.argv.index('--limit') + 1])
only_unverified = '--all' not in sys.argv

slugs = [s for s in links if not (only_unverified and report.get(s, {}).get('ok'))]
if limit:
    slugs = slugs[:limit]

def fetch(url):
    req = urllib.request.Request('https://r.jina.ai/' + url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read().decode('utf-8', 'replace')

ok = bad = err = 0
for i, slug in enumerate(slugs, 1):
    url = links[slug]
    want = targets.get(slug, '')
    want_q = ''
    if 'q=' in want:
        want_q = urllib.parse.unquote(want.split('q=')[1].split('&')[0])
    try:
        txt = fetch(url)
        final = ''
        for line in txt.splitlines():
            if line.startswith('Final URL:'):
                final = line.split(':', 1)[1].strip()
                break
        fq = ''
        if 'q=' in final:
            fq = urllib.parse.unquote(final.split('q=')[1].split('&')[0])
        good = final.startswith('https://www.coupang.com/') and 'lptag=AF8120266' in final and (not want_q or fq == want_q)
        report[slug] = {'url': url, 'ok': good, 'final': final[:300], 'want_q': want_q, 'got_q': fq,
                        'checked_at': datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(timespec='seconds')}
        if good:
            ok += 1
        else:
            bad += 1
            print('BAD', slug, url, '| want', want_q, '| got', fq, '| final', final[:150])
    except Exception as e:
        report[slug] = {'url': url, 'ok': False, 'error': str(e)[:200],
                        'checked_at': datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(timespec='seconds')}
        err += 1
        print('ERR', slug, url, str(e)[:120])
    time.sleep(0.6)

json.dump(report, open(report_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
tot_ok = sum(1 for v in report.values() if v.get('ok'))
print(json.dumps({'checked_now': len(slugs), 'ok': ok, 'bad': bad, 'err': err, 'total_ok_in_report': tot_ok, 'links': len(links)}, ensure_ascii=False))
