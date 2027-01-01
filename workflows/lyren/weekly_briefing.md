# weekly_briefing

**Owner:** lyren · **Accessible by:** all

Plans the user's week: calendar commitments, deadlines from the task system, and a study or work plan, in one run from live data.

## Window (Non-Negotiable)

The window is **the next 7 days: today through today + 6**, in the user's timezone (`context/me.md`). If today is a Thursday, it ends next Wednesday. Compute the seven dates once and use them in every step. If the user names another range, use that one.

## Scope (Non-Negotiable)

Run all of it when the user asks to set up, plan or fix their week. Words that stress one part ("get my *calendar* ready", "what's due this week") do not narrow it.

- **Show every section.** If one is empty, say so ("No deadlines in this window"). Never drop it.
- **A failed source is not an empty one.** If the calendar or the task system fails, try to fix it. If it still fails, say which one, finish the other sections, and mark what is missing. Never guess its data.
- **The calendar is the source of truth for commitments.** If something is not on it, do not assume it.

## Steps

### 1. Calendar

Read the events in the window from the connected calendar (`context/work.md` says which connector and which calendars count).

- Include what the user accepted or created. Leave out what they declined.
- Show all-day events as information, not as busy time, unless they block the day.
- A shared or public calendar (school, team, company) lists events that the user may not attend. Use only the ones they accepted.

### 2. Deadlines

Read open items due in the window from the task system. `context/work.md` defines its fields.

- Also show large items due on the day after the window, because their preparation falls inside it.
- A search in some task systems returns related items, not exact matches, and old ones too. Open each candidate and check its due date and status before you use it.
- List items that look wrong (a duplicate, someone else's task, out of date) for the user. Do not change them.

Sort each item:

| | Fixed time | Flexible |
| --- | --- | --- |
| Examples | Exam, meeting, live presentation | Essay, report, problem set |
| Work happens | On the days before, never on the day | Any day up to the due date |
| If overdue | Leave it out | Keep it, and mark it OVERDUE |

If it is not clear, treat it as flexible. Time: 60 minutes or more becomes 90, 30 to 60 becomes 45, under 30 becomes 30. Zero means no preparation, so list it and do not plan it.

### 3. Plan

Start `week-planner` (`.assistants/lyren/sub-agents/week-planner.md`) with:

- `events`: the timed events per day
- `tasks`: name, time in minutes, due date, importance, and fixed time or flexible
- `window_start_date` and `window_end_date`
- `time_blocks`: true only if the user wants clock times

It returns the work for each day. If it fails, or your harness has no sub-agents, follow the same file yourself.

Skip the plan only if there is nothing to plan, and say so.

### 4. Put it on the calendar, only if the user wants that

By default, work appears in the briefing as a task, a day and a time budget, with no clock time. If the user wants blocks, show them first. After a yes, pass them to `calendar-blocker` (`.assistants/lyren/sub-agents/calendar-blocker.md`), which skips what already exists.

### 5. Write the briefing

Short and easy to scan. Name days by weekday and date.

```
Window: [first day] – [last day]

AT A GLANCE
[The main deadlines and commitments]

COMMITMENTS
[day] — [time, event]

DEADLINES
[day] — [item, importance, time] [(fixed time) or OVERDUE]

PLAN
[day] — [what to work on, time budget]

CALENDAR
[N blocks created, M skipped. Or: nothing added. Or: proposed N blocks, say yes to add them]
```

Below it, list what you could not read and what needs the user's decision.

## To receive it every week

Add a row to `JOBS` in `tools/cantos/scheduled_tick.py`. A scheduled run never writes to the calendar, because nobody is there to say yes.

## After a run

If the user corrects the filter, the format or the plan, change this file or the sub-agent's file in the same session.
