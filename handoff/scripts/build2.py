"""Chase's Lesson Den plan generator. Writes ../data/schedule.json; copy it to ../../lib/schedule.json.

Run from this folder:  python3 build2.py && cp ../data/schedule.json ../../lib/schedule.json

Chase: 1st grade, Arizona. The skill lists in ../data/ come from ixl_extract.py. Each IXL subject is
optional: a subject is planned only if its skill list exists in ../data/.

Skill list formats (same as Sage's Den, see docs/PROJECT_GUIDE.md section 9):
  math_raw.txt, ela_raw.txt, sci_raw.txt   "## Category" lines, then "CODE|Skill name|/ixl/path" lines, in IXL order
  ss_raw.txt                               "## Category" lines, then "url-slug|Skill name|/ixl/path" lines
  The /ixl/path (e.g. /math/grade-1/skip-count-by-fives) is optional; it makes the "Open in IXL" link.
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
            f = [x.strip() for x in ln.split('|')]
            out.append({'code': f[0], 'name': f[1], 'category': cat, 'path': f[2] if len(f) > 2 else ''})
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

# Calendar: Mesa Public Schools 2026-27 (same as Sage's Den), starting Nov 30, 2026.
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
        # Row: [code, name, category, IXL path]. The path makes the "Open in IXL" link; the id is still the code.
        day[k] = [[l['code'], l['name'], l['category']] + ([l['path']] if l['path'] else []) for l in chunk]
    days.append(day)
assert all(idx[k] == len(streams[k]) for k in streams)

# Reading & writing, written for a 1st grader (a grown-up reads along or helps write).
# Ids: read-YYYY-MM-DD, write-YYYY-MM-DD, report-YYYY-MM (never change these formats).
# Each month has a theme: it picks the book idea on the daily reading and the weekly writing prompts.
# A month uses its prompts in order, one per week, on the last school day of that week.
MONTHS = {
    '2026-11': ('fall and being thankful', []),
    '2026-12': ('winter and holidays', [
        "What is your favorite thing about winter? Draw it and write 2 sentences about it.",
        "Tell about a holiday or family tradition. Who is there, and what do you do?",
        "Write a thank-you note to someone who helps you.",
        "If you could give anyone a gift, who would get it and what would it be? Why?",
        "Draw a snowman and write 3 words that describe it.",
    ]),
    '2027-01': ('the new year and winter weather', [
        "Write about winter break. What was the best part?",
        "Something new I want to learn this year is... Finish the sentence and write why.",
        "What is the weather like today? Draw it and write what you should wear.",
        "Write about a time you kept trying until you could do something.",
        "If you could make a new rule for your house, what would it be? Why?",
    ]),
    '2027-02': ('friendship and kindness', [
        "Write about a friend. What do you like to do together?",
        "Make a card for someone you love. Write why they are special.",
        "If you were the president for a day, what would you do?",
        "Write 3 kind things you can do for someone this week.",
        "Write about a time someone was kind to you. How did it feel?",
    ]),
    '2027-03': ('spring and growing things', [
        "What do you see outside in spring? Draw it and write 2 sentences about it.",
        "What did you do over spring break? Write about the best day.",
        "Write how to plant a seed. Use first, next, then and last.",
        "If you were a bug in a garden, what would you see?",
        "What is your favorite fruit or vegetable? Write why you like it.",
    ]),
    '2027-04': ('animals and our Earth', [
        "What is your favorite animal? Write 3 facts about it.",
        "If you had a puppy, what would you name it? What would you do together?",
        "Write about how an animal takes care of its babies.",
        "Earth Day: write 2 ways you can help take care of the Earth.",
        "Pretend you are an animal. Write about your day.",
    ]),
    '2027-05': ('summer and looking back at 1st grade', [
        "Make a card for Mom or another special grown-up. Write why you love them.",
        "What was your favorite thing you learned in 1st grade? Write about it.",
        "What do you want to do this summer? Draw it and write about it.",
        "What are you excited about for 2nd grade? Write 2 sentences.",
        "Write a thank-you note to someone who helped you learn this year.",
    ]),
}
# Daily reading changes with the weekday so it doesn't feel the same every day.
READING = {
    0: "Read a book out loud to a grown-up for 15 minutes",
    1: "Read for 15 minutes, then tell a grown-up who was in the story",
    2: "Listen to a grown-up read for 15 minutes, then find 3 words you can read by yourself",
    3: "Reread a favorite book for 15 minutes in your best reading voice",
    4: "Read for 15 minutes, then tell a grown-up your favorite part",
}
bym = collections.defaultdict(list)
for x in sd: bym[x.strftime('%Y-%m')].append(x)
lastofmonth = {v[-1] for k, v in bym.items() if k != '2026-11'}  # no book share for the 1-day first month
byweek = collections.defaultdict(list)
for x in sd: byweek[x - dt.timedelta(x.weekday())].append(x)
lastofweek = {v[-1] for v in byweek.values()}
weekinmonth = collections.Counter()
for day in days:
    x = dt.date.fromisoformat(day['d']); ym = x.strftime('%Y-%m'); theme, prompts = MONTHS[ym]
    t = [['read-' + day['d'], READING[x.weekday()] + '. Book idea this month: ' + theme + '.', 'Daily reading']]
    if x in lastofweek:
        assert weekinmonth[ym] < len(prompts), 'add more writing prompts for ' + ym
        t.append(['write-' + day['d'], 'Weekly writing: ' + prompts[weekinmonth[ym]], 'Weekly writing'])
        weekinmonth[ym] += 1
    if x in lastofmonth:
        t.append(['report-' + ym, x.strftime('%B') + ' book share: pick your favorite book from this month. Draw the best part, write one sentence about it, and tell a grown-up what happened.', 'Monthly book share'])
    day['r'] = t

json.dump(days, open(DATA + 'schedule.json', 'w'), separators=(',', ':'))
c = collections.Counter()
for day in days: c[(day['w'], sum(len(day[k]) for k in streams))] += 1
print(len(days), 'school days', days[0]['d'], 'to', days[-1]['d'], sorted(c.items()))
print(sum(len(d['r']) for d in days), 'reading/writing tasks;', len(lastofmonth), 'monthly', len(lastofweek), 'weekly')
print('book shares on', sorted(x.isoformat() for x in lastofmonth)); print('writing per month', dict(weekinmonth))
