# Course Catalog Format (scraper output → planner)

**For:** Nick (scraper), from Evan (AI planner)
**Status:** what the planner needs from the scraped UT data. It builds on Nick's existing
`nick_work/course_planner/models.py` and `nick_work/data/sample/sample_courses.json`, so most of
this already matches his format. The changes are marked **[CHANGE]**.

## Why the format matters

The catalog is the **trusted** data source. Three parts of the system read it:

1. **The AI planner (Evan).** It embeds each course's `title` + `description` to find relevant
   courses (RAG), shows the LLM each section's times, and only lets the LLM choose `section_id`s
   that exist in this file.
2. **The verifier (Victoria, Lean).** It checks prerequisites, credit hours, time conflicts and
   duplicate courses using `course_id`, `credit_hours`, `prerequisites` and `meetings`.
3. **The UI.** It shows course titles, sections and times.

Anything wrong in this file becomes a wrong answer that the verifier will still call "verified",
so **correctness matters more than coverage**. It is better to leave out a course we can't parse
cleanly than to include it with guessed data.

## File

- **One JSON file per semester**, UTF-8, at `data/ut_catalog_<semester>.json`
  (e.g. `data/ut_catalog_fall2026.json`) in the repo root `data/` folder.
- **[CHANGE]** The top level is an object, not a bare list:

```json
{
  "semester": "Fall 2026",
  "source": "https://registrar.utexas.edu/schedules/272/...",
  "scraped_at": "2026-12-06T14:00:00",
  "courses": [ /* Course objects, exactly as in Nick's models.py */ ],
  "course_titles": { "M408C": "Differential and Integral Calculus", "...": "..." }
}
```

- `course_titles` **[CHANGE, new]** maps **every course ID that appears anywhere in the file**,
  including IDs that only appear inside `prerequisites` (courses not offered this semester), to
  its title. The planner needs it to turn "I've taken Calc I" into `M408C` even when M408C isn't
  offered this semester. If a title is unknown, use the ID itself as the title.

## Course object

Same fields as Nick's `Course` model:

| Field | Type | Required | Rules |
|---|---|---|---|
| `course_id` | string | yes | Uppercase, **no spaces**: `"ECE302"`, `"M408C"`, `"CS429"`. Same normalization as `normalize_course_id` in `eligibility.py`. Unique within the file. |
| `department` | string | yes | e.g. `"ECE"`. |
| `title` | string | yes | Human-readable, e.g. `"Introduction to Electrical Engineering"`. |
| `description` | string | yes, **non-empty** | Used for embedding search, so it must be meaningful. If UT gives none, use the course catalog description; if that's missing too, repeat the title. Never `""`. |
| `credit_hours` | integer > 0 | yes | A whole number. **Skip variable-credit courses** (e.g. "1–3 hours") rather than guessing. |
| `semester` | string | yes | Same value as the top-level `semester`. |
| `prerequisites` | list of lists of strings, or `null` | yes | See below. |
| `sections` | list of Section | yes, at least 1 | Section IDs unique across the **whole file**, not just within the course. |

### Prerequisites

Keep Nick's current encoding: **a list of alternatives, each one a list of courses that are all
required.**

```json
"prerequisites": []                              // no prerequisites
"prerequisites": [["ECE306"]]                    // needs ECE306
"prerequisites": [["ECE302", "M427J"]]           // needs ECE302 AND M427J
"prerequisites": [["M408D"], ["M408L", "M408S"]] // needs M408D, OR (M408L AND M408S)
"prerequisites": null                            // couldn't parse; see below
```

- Every ID inside uses the same normalization as `course_id` and must appear in `course_titles`.
- **`null` means "we couldn't parse the prerequisite text".** The planner will **exclude** these
  courses rather than risk recommending something the student can't take. Please also log how
  many courses ended up `null`, so we can say in the report how much of the catalog was usable.
- Not represented, so drop them while parsing and note it in the report: minimum grades
  ("with a grade of at least C-"), co-requisites ("credit or registration for"), consent of
  instructor, and class standing. If a prerequisite is *only* one of these, use `[]`.
- **How the planner uses this (for the report and Q&A):** Victoria's Lean verifier takes a flat
  list where every course is required. With one alternative (`[[...]]`), the conversion loses
  nothing. With several alternatives, the planner keeps the **first alternative the student has
  already satisfied**, or else the first one. So the verifier may reject a schedule that is
  actually fine, but it can never accept one that isn't. **Please put the most common route
  first** when there are several.

## Section object

Same fields as Nick's `Section` model:

| Field | Type | Required | Rules |
|---|---|---|---|
| `section_id` | string | yes | UT's 5-digit unique number as a string, e.g. `"52540"`. Unique across the whole file. |
| `instructor` | string or `null` | no | |
| `status` | `"open"`, `"closed"`, `"waitlisted"` or `"unknown"` | no | The planner currently shows all sections. Fill it in if available, because we may filter closed sections later. |
| `meetings` | list of Meeting | yes, at least 1 | One entry per distinct (days, start, end) block. A lecture plus a lab at a different time is **two** meetings in the same section. |

**Skip sections with no fixed meeting time** (web-based, "TBA", internet sections). The verifier
can't check conflicts for them. Drop a course if it ends up with no sections.

## Meeting object

Same fields as Nick's `Meeting` model:

| Field | Type | Required | Rules |
|---|---|---|---|
| `days` | list of `"M"`, `"T"`, `"W"`, `"TH"`, `"F"` | yes, at least 1 | No duplicates. UT's `"TTH"` becomes `["T","TH"]`; `"MWF"` becomes `["M","W","F"]`. **[CHANGE]** Add `"S"` (Saturday) if any UT section meets then; otherwise skip those sections. |
| `start_time` | `"HH:MM:SS"`, 24-hour | yes | `"14:00:00"`, not `"2:00 p.m."`. |
| `end_time` | `"HH:MM:SS"`, 24-hour | yes | After `start_time`, and on the same day (no meetings past midnight). |
| `location` | string or `null` | no | e.g. `"EER 1.516"`. |

The planner converts these for Victoria's verifier as follows: day `M`=1 … `F`=5, `S`=6; times
become minutes after midnight. Nick doesn't need to do this.

## Example (complete, minimal)

```json
{
  "semester": "Fall 2026",
  "source": "https://registrar.utexas.edu/schedules/272/print/front",
  "scraped_at": "2026-12-06T14:00:00",
  "courses": [
    {
      "course_id": "ECE319K",
      "department": "ECE",
      "title": "Introduction to Embedded Systems",
      "description": "Embedded system design using microcontrollers: I/O interfacing, interrupts, and real-time programming.",
      "credit_hours": 3,
      "semester": "Fall 2026",
      "prerequisites": [["ECE306"], ["CS312"]],
      "sections": [
        {
          "section_id": "16100",
          "instructor": "Valvano",
          "status": "open",
          "meetings": [
            {"days": ["T", "TH"], "start_time": "09:30:00", "end_time": "11:00:00", "location": "EER 1.516"},
            {"days": ["F"], "start_time": "13:00:00", "end_time": "14:00:00", "location": "EER 1.810"}
          ]
        }
      ]
    }
  ],
  "course_titles": {
    "ECE319K": "Introduction to Embedded Systems",
    "ECE306": "Introduction to Computing",
    "CS312": "Introduction to Programming"
  }
}
```

## Checklist before handing over a file

- [ ] Loads with Nick's Pydantic `Course` model, with no validation errors.
- [ ] No duplicate `course_id`, and no duplicate `section_id` anywhere in the file.
- [ ] Every `description` is non-empty.
- [ ] Every ID inside `prerequisites` is in `course_titles`, and so is every `course_id`.
- [ ] All times are 24-hour `HH:MM:SS`, with start < end.
- [ ] Counts reported: courses kept, and courses or sections skipped for each reason (variable
      credit, no meeting time, `null` prerequisites). These go in the report.
- [ ] Spot-check 5 courses by hand against the UT site (times, credits, prerequisites).

## Scope suggestion

For the demo, one or two departments (e.g. ECE + M + CS + PHY, roughly 100–300 courses) is
plenty, and keeps the embedding step fast on a laptop. Their prerequisites should mostly point
inside the scraped set, so the demo is realistic.
