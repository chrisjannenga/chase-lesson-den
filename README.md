# Chase's Lesson Den

> **Full documentation:** [`docs/PROJECT_GUIDE.md`](docs/PROJECT_GUIDE.md) explains how everything works. It was written for Sage's Den, which this app copies. The section at the top of the guide lists what is different here.

Chase's daily homeschool plan as a Next.js app: a Today view, a Catch-up list and a Week view, with paw-print check-offs that are saved online so every device shows the same thing. It's a copy of Sage's Lesson Den with a blue theme and a German Shepherd puppy as the mascot.

## Status: the base is built, the lessons come next

- **Done:** the app, the blue theme, the German Shepherd mascot and icons, saving and syncing (Chase's own Redis key and browser storage keys), and a starter plan.
- **Starter plan:** 110 school days, Mon Nov 30, 2026 to Thu May 27, 2027, on the **Mesa Public Schools 2026-27 calendar (assumed to be the same as Sage's, still to be confirmed)**. Each day has only **Reading & Writing**: 30 minutes of reading, a weekly writing prompt on the last school day of each week, and a monthly book report on the last school day of Dec through May.
- **To do:** add Chase's IXL subjects (grade, state, skill lists, skills already finished), choose his book, and confirm the calendar. Put the skill lists in `handoff/data/` (formats are in `handoff/scripts/build2.py`) and run the generator. Math, Language Arts, Science and Social Studies sections then show up on their own.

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

```bash
cd handoff/scripts && python3 build2.py && cp ../data/schedule.json ../../lib/schedule.json
```

If the calendar changes, update the days off in both `build2.py` and `offLabel()` in `lib/dates.ts`.
