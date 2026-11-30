"""Turn saved IXL pages into the skill lists build2.py reads (../data/*_raw.txt).

Usage, from this folder (pages saved with curl into some folder PAGES):
  python3 -I ixl_extract.py PAGES

Expected files in PAGES (curl -L -A "Mozilla/5.0" https://www.ixl.com/<path> -o <name>):
  math_plan.html     math/skill-plans/arizona-mathematics-standards-grade-1
  ela_plan.html      ela/skill-plans/arizona-english-language-arts-standards-grade-1
  sci_plan.html      science/skill-plans/arizona-science-standards-grade-1
  math_grade.html    math/grade-1
  ela_grade.html     ela/grade-1
  sci_grade.html     science/grade-1
  ss_grade.html      social-studies/grade-1     (IXL has no Arizona social studies plan)

Math and ELA: the skills in the Arizona Grade 1 plan (the state standards), in the order and under
the lettered categories of IXL's Grade 1 page, which runs in teaching order (counting before word
problems, and so on). Plan skills that are not on the Grade 1 page are slotted in after the
skill that comes before them in the plan, and reported. Science takes every skill on the Grade 1 science page.
Social studies takes the whole Grade 1 page and uses the URL slug as the code, like Sage's Den.
"""
import html, json, os, re, sys

PAGES = sys.argv[1]
OUT = '../data/'


def plan_skills(fn):
    s = open(os.path.join(PAGES, fn), encoding='utf-8').read()
    k = 'window.__SKILL_PLAN_REACT_CONFIG__ = '
    cfg = json.JSONDecoder().raw_decode(s[s.index(k) + len(k):])[0]
    out = {}
    def walk(sec):
        if sec.get('isAlsoConsiderSection'): return
        for x in sec.get('skills', []):
            out.setdefault(x['permacode'], (x['skillName'], x['url']))
        for c in sec.get('childSections', []): walk(c)
    for sec in cfg['sections']: walk(sec)
    return out


def grade_skills(fn):
    """[(category, code, slug, name, path)] in page order, from the grade page's skill tree."""
    s = open(os.path.join(PAGES, fn), encoding='utf-8').read()
    out = []
    parts = re.split(r'class="skill-tree-(?:supercategory-)?category[ "]', s)[1:]
    for p in parts:
        m = re.search(r'<span class="category-name">([^<]*)</span>', p)
        if not m: continue
        cat = html.unescape(m.group(1)).strip()
        for a in re.finditer(r'<a\s+href="([^"]+)"\s+class="skill-tree-skill-link"(.*?)>\s*<span class="skill-tree-skill-name">([^<]*)</span>', p, re.S):
            href, attrs, name = a.groups()
            pc = re.search(r'data-permacode="([^"]*)"', attrs)
            path = '/' + href.split('ixl.com/', 1)[-1].lstrip('/').split('?')[0].rstrip('/')
            out.append((cat, pc.group(1) if pc else '', path.split('/')[-1], html.unescape(name).strip(), path))
    return out


def write(fn, rows):
    with open(OUT + fn, 'w', encoding='utf-8') as f:
        cat = None
        for c, code, name, path in rows:
            if c != cat:
                f.write('## ' + c + '\n'); cat = c
            f.write(code + '|' + name + '|' + path + '\n')


for key, label in [('math', 'math'), ('ela', 'ela')]:
    plan = plan_skills(key + '_plan.html')
    grade = grade_skills(key + '_grade.html')
    rows, seen = [], set()
    for cat, code, slug, name, path in grade:
        if code in plan and code not in seen:
            rows.append((cat, code, name, path)); seen.add(code)
    # Plan skills missing from the grade page go right after the skill before them in the plan,
    # in that skill's category (at the very start if nothing before them was kept).
    extra = [(c, v) for c, v in plan.items() if c not in seen]
    order = list(plan)
    for c, (name, url) in extra:
        prev = [p for p in order[:order.index(c)] if p in seen]
        at = max(i for i, r in enumerate(rows) if r[1] == prev[-1]) + 1 if prev else 0
        rows.insert(at, (rows[at - 1][0] if at else rows[0][0], c, name, url)); seen.add(c)
    write(key + '_raw.txt', rows)
    cats = []
    for r in rows:
        if r[0] not in cats: cats.append(r[0])
    print(f'{label}: plan {len(plan)} skills, grade page {len(grade)}, kept {len(rows)} in {len(cats)} categories;',
          f'{len(extra)} plan skills not on the grade page:', [v[1] for _, v in extra][:8])

# Science: every skill on IXL's Grade 1 science page (more than the 23 in the Arizona plan).
rows, seen = [], set()
for cat, code, slug, name, path in grade_skills('sci_grade.html'):
    if code and code not in seen:
        rows.append((cat, code, name, path)); seen.add(code)
missing = set(plan_skills('sci_plan.html')) - seen
write('sci_raw.txt', rows)
print(f'science: {len(rows)} skills in {len({r[0] for r in rows})} categories (all of Grade 1);',
      f'Arizona plan skills not on the page: {sorted(missing)}')

ss = grade_skills('ss_grade.html')
seen = set(); rows = []
for cat, code, slug, name, path in ss:
    if slug not in seen:
        rows.append((cat, slug, name, path)); seen.add(slug)
write('ss_raw.txt', rows)
print(f'social studies: {len(rows)} skills in {len({r[0] for r in rows})} categories')
