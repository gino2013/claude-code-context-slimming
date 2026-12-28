#!/usr/bin/env python3
"""Daily token usage from local Claude Code transcripts. No model calls.
每日 token 用量，讀本機對話檔。
Usage: python3 tokens.py [days]"""
import datetime as dt, glob, json, os, statistics, sys

days = int(sys.argv[1]) if len(sys.argv) > 1 else 14
since = dt.date.today() - dt.timedelta(days=days - 1)
seen, D = set(), {}
for f in glob.glob(os.path.expanduser('~/.claude*/projects/**/*.jsonl'), recursive=True):
    if os.path.getmtime(f) < dt.datetime.combine(since, dt.time()).timestamp():
        continue
    first = True
    for line in open(f, errors='ignore'):
        if '"usage"' not in line:
            continue
        try:
            d = json.loads(line)
            m = d['message']; u = m['usage']
            day = dt.datetime.fromisoformat(d['timestamp'].replace('Z', '+00:00')).astimezone().date()
        except Exception:
            continue
        ctx = sum(u.get(k, 0) for k in ('input_tokens', 'cache_read_input_tokens', 'cache_creation_input_tokens'))
        if not ctx:
            continue
        start, first = first and not d.get('isSidechain'), False
        if day < since or m.get('id') in seen:
            continue
        seen.add(m.get('id'))
        r = D.setdefault(day, {'n': 0, 'ctx': 0, 'out': 0, 'new': 0, 'start': []})
        r['n'] += 1; r['ctx'] += ctx; r['out'] += u.get('output_tokens', 0)
        r['new'] += ctx - u.get('cache_read_input_tokens', 0)
        if start:
            r['start'].append(ctx)

print('date   calls    start avg/call   new M  out M    in M')
for day, r in sorted(D.items()):
    s = f"{statistics.median(r['start'])/1000:.1f}k" if r['start'] else '-'
    print(f"{day:%m-%d} {r['n']:6} {s:>8} {r['ctx']/r['n']/1000:8.1f}k {r['new']/1e6:8.2f} {r['out']/1e6:6.2f} {r['ctx']/1e6:8.1f}")
