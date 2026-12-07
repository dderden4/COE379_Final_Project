# System Requirements

## Overview

The AI College Course Planner will generate a personalized semester
schedules based on a student's academic progress, course preferences,
and scheduling requirements. The Formal Methods component will verify
that the schedules generated satisfy all of the defined constraints
before being presented as a verified schedule to the student.

## Functional Requirements

| ID | System Requirement | Verification Method |
|---|---|---|
| REQ-01 | The system shall accept a student's completed courses. | Functional Testing |
| REQ-02 | The system shall accept student scheduling preferences. | Functional Testing |
| REQ-03 | The system shall generate candidate semester schedules. | Functional Testing |
| REQ-04 | All courses in a verified schedule shall exist in the trusted course catalog. | Formal Verification |
| REQ-05 | All prerequisite requirements shall be satisfied in a verified schedule. | Formal Verification |
| REQ-06 | Verified schedules shall satisfy the minimum credit-hour requirement. | Formal Verification |
| REQ-07 | Verified schedules shall satisfy the maximum credit-hour requirement. | Formal Verification |
| REQ-08 | Verified schedules shall contain no overlapping class times. | Formal Verification |
| REQ-09 | The system shall reject candidate schedules that violate mandatory constraints. | Automated Testing |
| REQ-10 | The system shall terminate after a bounded number of revision attempts. | Automated Testing |
| REQ-11 | The system shall notify the student if no verified schedule is generated. | Functional Testing |
| REQ-12 | The system shall attempt to satisfy student course preferences. | Performance Evaluation |

## Formal Safety Property

A schedule will only be presented as verified if:

- All selected sections exist in the trusted course catalog.
- All prerequisite requirements are satisfied.
- Total credit hours are greater than or equal to the minimum.
- Total credit hours are less than or equal to the maximum.
- No class times overlap.
- No course appears twice (two sections of the same course).
- All meeting times are well-formed (start before end, within one day).

## Assumptions

- The course catalog is treated as a trusted data source.
- Student academic records are assumed to be accurate.
- AI-generated schedules are treated as untrusted until verified.
- Initial development and testing will use a synthetic course dataset.
- Optional student preferences are distinguished from mandatory constraints.
- The maximum number of revision attempts is 3 (`MAX_ATTEMPTS` in `planner/config.py`).

## Use of AI

ChatGPT was used to assist with drafting and formatting the documentation
and ensuring all relevant project requirements and considerations were included.

