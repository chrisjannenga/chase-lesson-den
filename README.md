# Chase's Lesson Den

> **Full documentation:** [`docs/PROJECT_GUIDE.md`](docs/PROJECT_GUIDE.md) explains how everything works. It was written for Sage's Den, which this app copies. The section at the top of the guide lists what is different here.

Chase's daily homeschool plan as a Next.js app: a Today view, a Catch-up list and a Week view, with paw-print check-offs that are saved online so every device shows the same thing. It's a copy of Sage's Lesson Den with a blue theme and a German Shepherd puppy as the mascot.

## The plan

- **1st grade, Arizona.** Follows the **Mesa Public Schools 2026-27 calendar**: 110 school days, Mon Nov 30, 2026 to Thu May 27, 2027. No school on Nov 25-27 (Thanksgiving), Dec 18 to Jan 1 (winter break), Jan 18 (MLK), Feb 15 (Presidents Day), Mar 8-12 (spring break), Mar 26 (spring holiday) and May 31 (Memorial Day).
- **481 IXL lessons** still to do, about 4.4 per school day (5 on Mon/Tue/Fri, 3-4 on Wed/Thu), all four subjects moving along together and finishing in the last week:
  - 144 math: IXL's Arizona Grade 1 math plan (276 skills) minus the 132 Chase has finished,
  - 199 language arts: IXL's Arizona Grade 1 ELA plan (220) minus 21 finished,
  - 63 science: all of IXL's Grade 1 science (72, including the 23 in the Arizona plan) minus 9 finished,
  - 75 social studies: all of IXL's Grade 1 social studies (IXL has no Arizona plan for it).
- Each subject runs in the order of IXL's Grade 1 page (for example math starts with counting, ELA with phonics), under that page's categories. Skills Chase had already finished on IXL as of Nov 30, 2026 (SmartScore 100 or a medal) are left out; the list is in `handoff/data/completed.md`. Skills he has started stay in.
- A **Reading & Writing** section written for a 1st grader, with a theme each month (Dec winter and holidays, Jan new year and winter weather, Feb friendship and kindness, Mar spring and growing things, Apr animals and our Earth, May summer and looking back at 1st grade):
  - every school day, 15 minutes of reading that changes by weekday (read aloud to a grown-up, listen and find 3 words, reread a favorite...), with a book idea for the month's theme,
  - a short weekly writing prompt (draw and write 2-3 sentences) on the last school day of each week, some tied to the calendar: winter break, Valentine's, Presidents Day, spring break, Earth Day, Mother's Day,
  - a monthly book share on the last school day of Dec through May: draw the best part of a favorite book, write a sentence, tell a grown-up.
- Every IXL lesson has an **Open in IXL** button that opens that exact skill in a new tab (on the phone it shortens to "IXL"). Sign the tablet's browser in to IXL as Chase once, and the practice is saved to his account. Ticking the lesson in the Den is still a separate tap.
- One user, no sign-in. Anyone with the web address can see and tick lessons, so keep the address to yourselves.

## Try it on your computer

```bash
npm install
npm run dev
```

Open http://localhost:3000. With no database connected, check-offs are saved in a small file in `.data/`.

## Put it online (Vercel + Upstash Redis, both free to start)

Use a **new** Vercel project and a **new** Upstash database, separate from Sage's, so the two children's check-offs never mix.

1. In Vercel, choose **Add New > Project**, pick the `chase-lesson-den` repository, and click **Deploy**.
2. In the Vercel project, open the **Storage** tab, choose **Upstash Redis** (from the Marketplace), create a free database, and connect it to the project.
3. **Redeploy** so the app picks up the database.
4. On the tablet: **Share > Add to Home Screen**.

If the page shows "Can't reach the saved list right now" at the bottom, the database is not connected yet, or the project wasn't redeployed after connecting it.

## How saving works

- The saved list is one Redis set, `chase-den:done`, holding ids: `m-<IXL code>`, `e-<IXL code>`, `s-<IXL code>`, `h-<IXL url slug>`, and `read-YYYY-MM-DD`, `write-YYYY-MM-DD`, `report-YYYY-MM`. Never change these formats, or saved check-offs disappear.
- The API only accepts ids that are in the plan.
- Browser storage keys are `chase-den-done-v1` and `chase-den-pending-v1`, so they never clash with Sage's Den on a shared browser.

## Changing the plan

The skill lists are in `handoff/data/` (`math_raw.txt`, `ela_raw.txt`, `sci_raw.txt`, `ss_raw.txt`). They were made from IXL's pages by `handoff/scripts/ixl_extract.py` (Nov 30, 2026); its top comment says which pages to save.

To update what Chase has finished: sign in to IXL as Chase, save these pages with File > Save Page As ("Webpage, HTML only"): the Arizona Grade 1 math and ELA skill plans, and the Grade 1 science and social studies pages. Then, from `handoff/scripts/`:

```bash
python3 -I ixl_done.py --math MATH.html --ela ELA.html --sci SCIENCE.html --ss SOCIAL.html
```

This rewrites `handoff/data/done_{m,e,s,h}.txt` and `completed.md`. Don't commit the saved pages: they hold account details. Then regenerate:

```bash
cd handoff/scripts && python3 build2.py && cp ../data/schedule.json ../../lib/schedule.json
```

Check-offs follow the lesson, not the date, so re-spreading the plan keeps every tick. If the calendar changes, update the days off in both `build2.py` and `offLabel()` in `lib/dates.ts`.
