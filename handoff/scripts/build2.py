"""Chase's Lesson Den plan generator. Writes ../data/schedule.json; copy it to ../../lib/schedule.json.

Run from this folder:  python3 build2.py && cp ../data/schedule.json ../../lib/schedule.json

STARTER VERSION. The IXL subjects are optional: a subject is planned only if its skill list
exists in ../data/. Until then each school day holds just the Reading & Writing tasks.

Skill list formats (same as Sage's Den, see docs/PROJECT_GUIDE.md section 9):
  math_raw.txt, ela_raw.txt, sci_raw.txt   "## Category" lines, then "CODE|Skill name" lines, in IXL order
  ss_raw.txt                               "## A. Category" lines, then "url-slug|Skill name" lines
  done_<key>.txt                           optional, comma-separated codes/slugs already finished
                                           (done_m.txt, done_e.txt, done_s.txt, done_h.txt)
Categories stay in the order they appear in the file.
"""
import json, datetime as dt, collections, os, re

DATA = '../data/'
SOURCES = {'m': 'math_raw.txt', 'e': 'ela_raw.txt', 's': 'sci_raw.txt', 'h': 'ss_raw.txt'}


def parse(fn):
    out = []; cat = None
    for ln in open(fn):
        ln = ln.rstrip('\n')
        if ln.startswith('## '):
            cat = re.sub(r'^[A-Z]\. ', '', ln[3:]); continue
        if ln.strip():
            c, n = ln.split('|', 1); out.append({'code': c.strip(), 'name': n.strip(), 'category': cat})
    return out


def done_set(k):
    fn = DATA + 'done_' + k + '.txt'
    if not os.path.exists(fn): return set()
    return {x.strip() for x in open(fn).read().split(',') if x.strip()}


streams = {}
for k, fn in SOURCES.items():
    rows = parse(DATA + fn) if os.path.exists(DATA + fn) else []
    dn = done_set(k)
    streams[k] = [r for r in rows if r['code'] not in dn]
print('lessons per subject', {k: len(v) for k, v in streams.items()}, 'total', sum(len(v) for v in streams.values()))

# Calendar: ASSUMED Mesa Public Schools 2026-27 (same as Sage's Den). Confirm for Chase.
# Keep these days off in sync with offLabel() in lib/dates.ts.
START, END = dt.date(2026, 11, 30), dt.date(2027, 5, 27)
off = set()
def rng(a, b):
    d = dt.date(*a)
    while d <= dt.date(*b): off.add(d); d += dt.timedelta(1)
for a, b in [((2026,11,25),(2026,11,27)), ((2026,12,18),(2027,1,1)), ((2027,1,18),)*2, ((2027,2,15),)*2,
             ((2027,3,8),(2027,3,12)), ((2027,3,26),)*2, ((2027,5,31),)*2]:
    rng(a, b)
sd = []; d = START
while d <= END:
    if d.weekday() < 5 and d not in off: sd.append(d)
    d += dt.timedelta(1)

# Spread lessons: Mon/Tue/Fri weigh 10, Wed/Thu 7. Cumulative rounding per day, and each slot goes to
# the subject furthest behind its fair share, so all subjects move along together.
W = {0: 10, 1: 10, 2: 7, 3: 7, 4: 10}; wt = sum(W[x.weekday()] for x in sd)
idx = {k: 0 for k in streams}; cw = 0; days = []; N = sum(len(v) for v in streams.values()); done_n = 0
for i, x in enumerate(sd, 1):
    cw += W[x.weekday()]
    t = round(N * cw / wt) - done_n; done_n += t
    day = {'d': x.isoformat(), 'n': i, 'w': x.strftime('%a')}; take = {k: 0 for k in streams}
    for _ in range(t):
        k = max((k for k in streams if idx[k] + take[k] < len(streams[k])),
                key=lambda k: len(streams[k]) * cw / wt - (idx[k] + take[k]))
        take[k] += 1
    for k, v in streams.items():
        chunk = v[idx[k]:idx[k] + take[k]]; idx[k] += take[k]
        day[k] = [[l['code'], l['name'], l['category']] for l in chunk]
    days.append(day)
assert all(idx[k] == len(streams[k]) for k in streams)

# Reading & writing. Ids: read-YYYY-MM-DD, write-YYYY-MM-DD, report-YYYY-MM (never change these formats).
READING = 'Read your chapter book for 30 minutes'
PROMPTS = [
    "Retell what happened in the chapters you read, in your own words.",
    "Pick a character. What do they want, and what is getting in their way?",
    "Predict what will happen next, and give two clues from the book that support it.",
    "Describe your favorite scene so well that someone who has not read it can picture it.",
    "Find a new or tricky word. Write what it means and use it in a sentence.",
    "Compare two characters: how are they alike and how are they different?",
    "Write about a choice a character made. Would you have done the same? Why?",
    "Describe the setting. What does the place in the story look, sound and feel like?",
]
bym = collections.defaultdict(list)
for x in sd: bym[x.strftime('%Y-%m')].append(x)
lastofmonth = {v[-1] for k, v in bym.items() if k != '2026-11'}  # no report for the partial first month
byweek = collections.defaultdict(list)
for x in sd: byweek[x - dt.timedelta(x.weekday())].append(x)
lastofweek = {v[-1]: i for i, (k, v) in enumerate(sorted(byweek.items()))}
for day in days:
    x = dt.date.fromisoformat(day['d']); t = [['read-' + day['d'], READING, 'Daily reading']]
    if x in lastofweek:
        t.append(['write-' + day['d'], 'Weekly writing: write and submit something for your book report. ' + PROMPTS[lastofweek[x] % len(PROMPTS)], 'Weekly writing'])
    if x in lastofmonth:
        t.append(['report-' + x.strftime('%Y-%m'), 'Submit your ' + x.strftime('%B') + ' book report', 'Monthly book report'])
    day['r'] = t

json.dump(days, open(DATA + 'schedule.json', 'w'), separators=(',', ':'))
c = collections.Counter()
for day in days: c[(day['w'], sum(len(day[k]) for k in streams))] += 1
print(len(days), 'school days', days[0]['d'], 'to', days[-1]['d'], sorted(c.items()))
print(sum(len(d['r']) for d in days), 'reading/writing tasks;', len(lastofmonth), 'monthly', len(lastofweek), 'weekly')
print('reports on', sorted(x.isoformat() for x in lastofmonth))
