"""Read Chase's finished skills from IXL pages saved while signed in as him, and write the done lists
that build2.py uses to leave finished skills out of the plan.

Usage, from this folder (any of the four arguments may be left out):
  python3 -I ixl_done.py --math MATH_PLAN.html --ela ELA_PLAN.html --sci SCI_GRADE.html --ss SS_GRADE.html

Pages (saved with File > Save Page As, "Webpage, HTML only", while signed in as Chase):
  --math  https://www.ixl.com/math/skill-plans/arizona-mathematics-standards-grade-1
  --ela   https://www.ixl.com/ela/skill-plans/arizona-english-language-arts-standards-grade-1
  --sci   https://www.ixl.com/science/grade-1
  --ss    https://www.ixl.com/social-studies/grade-1

A skill counts as finished when its SmartScore is 100 or it shows a medal (the same rule as Sage's Den).
Skills he has started but not finished stay in the plan.

Writes ../data/done_m.txt, done_e.txt, done_s.txt, done_h.txt (comma-separated codes; social studies
uses the URL slug) and ../data/completed.md, a readable list of what he has finished.
The saved pages hold personal account details, so don't commit them; only the outputs.
"""
import argparse, datetime as dt, html, json, re

OUT = '../data/'


def plan_page(fn):
    """Skill plan page: scores live in the embedded JSON, keyed by skillId."""
    s = open(fn, encoding='utf-8').read()
    k = 'window.__SKILL_PLAN_REACT_CONFIG__ = '
    cfg = json.JSONDecoder().raw_decode(s[s.index(k) + len(k):])[0]
    assert cfg['userContext'].get('isSignedIn'), fn + ' was saved signed out: no scores in it'
    skills = {}
    def walk(sec):
        for x in sec.get('skills', []):
            skills.setdefault(x['skillId'], (x['permacode'], x['skillName']))
        for c in sec.get('childSections', []): walk(c)
    for sec in cfg['sections']: walk(sec)
    out = []
    for sid, v in (cfg.get('scores') or {}).items():
        sid = int(sid)
        if sid in skills:
            code, name = skills[sid]
            out.append((code, name, v.get('score', 0), False))
    return out


def grade_page(fn, use_slug):
    """Grade page: each skill <li> shows "(score)" and an optional medal image."""
    s = open(fn, encoding='utf-8').read()
    out = []
    for li in re.split(r'<li\s+class="skill-tree-skill-node', s)[1:]:
        a = re.search(r'<a\s+href="([^"]+)"\s+class="skill-tree-skill-link"(.*?)>\s*<span class="skill-tree-skill-name">([^<]*)</span>', li, re.S)
        if not a: continue
        href, attrs, name = a.groups()
        pc = re.search(r'data-permacode="([^"]*)"', attrs)
        code = href.rstrip('/').split('/')[-1] if use_slug or not pc else pc.group(1)
        sc = re.search(r'class="skill-tree-skill-score"[^>]*>\s*\((\d+)\)', li)
        medal = 'class="skill-tree-skill-medal"' in li
        if sc or medal:
            out.append((code, html.unescape(name).strip(), int(sc.group(1)) if sc else 0, medal))
    return out


ap = argparse.ArgumentParser()
for a in ('math', 'ela', 'sci', 'ss'): ap.add_argument('--' + a)
args = ap.parse_args()

SUBJ = [('math', 'm', 'Math', lambda f: plan_page(f)), ('ela', 'e', 'Language Arts', lambda f: plan_page(f)),
        ('sci', 's', 'Science', lambda f: grade_page(f, False)), ('ss', 'h', 'Social Studies', lambda f: grade_page(f, True))]
report = ['# Chase: IXL skills already finished', '',
          f'Read from IXL on {dt.date.today():%b %d, %Y}. Finished = SmartScore 100 or a medal. These are left out of the plan.', '']
for arg, key, title, fn in SUBJ:
    path = getattr(args, arg)
    if not path: continue
    rows = fn(path)
    done = {}
    for code, name, score, medal in rows:
        if score >= 100 or medal: done.setdefault(code, (name, score, medal))
    started = sorted({(c, n, sc) for c, n, sc, m in rows if c not in done and sc > 0}, key=lambda r: -r[2])
    open(OUT + 'done_' + key + '.txt', 'w').write(','.join(done))
    print(f'{title}: {len(done)} finished, {len(started)} started but not finished')
    report += [f'## {title}: {len(done)} finished', '']
    report += [f'- {n} (`{c}`)' + ('' if sc >= 100 else ' (medal)') for c, (n, sc, m) in done.items()]
    if started:
        report += ['', 'Started, still in the plan: ' + '; '.join(f'{n} ({sc})' for c, n, sc in started)]
    report.append('')
open(OUT + 'completed.md', 'w').write('\n'.join(report))
