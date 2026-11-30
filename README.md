# Chase's Lesson Den

> **Full documentation:** [`docs/PROJECT_GUIDE.md`](docs/PROJECT_GUIDE.md) explains how everything works. It was written for Sage's Den, which this app copies. The section at the top of the guide lists what is different here.

Chase's daily homeschool plan as a Next.js app: a Today view, a Catch-up list and a Week view, with paw-print check-offs that are saved online so every device shows the same thing. It's a copy of Sage's Lesson Den with a blue theme and a German Shepherd puppy as the mascot.

## The plan

- **1st grade, Arizona.** Follows the **Mesa Public Schools 2026-27 calendar**: 110 school days, Mon Nov 30, 2026 to Thu May 27, 2027. No school on Nov 25-27 (Thanksgiving), Dec 18 to Jan 1 (winter break), Jan 18 (MLK), Feb 15 (Presidents Day), Mar 8-12 (spring break), Mar 26 (spring holiday) and May 31 (Memorial Day).
- **594 IXL lessons**, about 5.4 per school day (6-7 on Mon/Tue/Fri, 4-5 on Wed/Thu), all four subjects moving along together and finishing in the last week:
  - 276 math: every skill in IXL's Arizona Grade 1 math plan,
  - 220 language arts: every skill in IXL's Arizona Grade 1 ELA plan,
  - 23 science: every skill in IXL's Arizona Grade 1 science plan,
  - 75 social studies: all of IXL's Grade 1 social studies (IXL has no Arizona plan for it).
- Each subject runs in the order of IXL's Grade 1 page (for example math starts with counting, ELA with phonics), under that page's categories. Skills Chase has already finished are not known yet, so none are left out (see below).
- A **Reading & Writing** section each day: 30 minutes of reading, a weekly writing prompt on the last school day of each week, and a monthly book report on the last school day of Dec through May.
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

To leave out skills Chase has finished, list their codes, comma-separated, in `handoff/data/done_m.txt` (math), `done_e.txt` (ELA), `done_s.txt` (science) or `done_h.txt` (social studies, using the URL slug). Then regenerate:

```bash
cd handoff/scripts && python3 build2.py && cp ../data/schedule.json ../../lib/schedule.json
```

Check-offs follow the lesson, not the date, so re-spreading the plan keeps every tick. If the calendar changes, update the days off in both `build2.py` and `offLabel()` in `lib/dates.ts`.
