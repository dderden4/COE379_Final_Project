# System Test Scenarios

## Overview

These test scenarios evaluate the functionality, reliability,
and accuracy of the AI College Course Planner. These scenarios will
be used to develop automated tests and evaluate the AI/ML and Formal
Methods components of the system.

## Test Cases

| Test ID | Test Scenario | Expected Result | Related Requirements |
|---|---|---|---|
| TC-01 | Generate a valid schedule satisfying all mandatory constraints. | Accept schedule. | REQ-03 through REQ-08 |
| TC-02 | Include a course with an unmet prerequisite. | Reject schedule. | REQ-05, REQ-09 |
| TC-03 | Include two courses with overlapping class times. | Reject schedule. | REQ-08, REQ-09 |
| TC-04 | Generate a schedule exceeding the maximum credit hours. | Reject schedule. | REQ-07, REQ-09 |
| TC-05 | Generate a schedule below the minimum credit hours. | Reject schedule. | REQ-06, REQ-09 |
| TC-06 | Include a course that does not exist in the trusted catalog. | Reject schedule. | REQ-04, REQ-09 |
| TC-07 | Generate a schedule equal to the maximum credit hours. | Accept schedule. | REQ-07 |
| TC-08 | Generate a schedule equal to the minimum credit hours. | Accept schedule. | REQ-06 |
| TC-09 | Include two classes with consecutive, non-overlapping meeting times. | Accept schedule. | REQ-08 |
| TC-10 | Generate a schedule that violates multiple mandatory constraints. | Reject schedule. | REQ-09 |
| TC-11 | Revise an initially invalid schedule using verification feedback. | Accept revised schedule if all constraints are satisfied. | REQ-03, REQ-09 |
| TC-12 | Submit a request for which no valid schedule can be generated. | Terminate within the retry limit and notify the student. | REQ-10, REQ-11 |
| TC-13 | Submit a malformed AI-generated schedule. | Reject schedule without presenting it as verified. | REQ-09 |
| TC-14 | Generate a valid schedule that does not satisfy an optional preference. | Accept schedule with reduced preference satisfaction. | REQ-12 |
| TC-15 | Submit a student's completed courses and scheduling preferences. | Successfully process student inputs. | REQ-01, REQ-02 |
| TC-16 | Simulate a failure of the Formal Methods verifier. | Do not present the schedule as verified. | REQ-09, REQ-11 |

## Testing Categories

### Functional Testing

- Student input processing
- Schedule generation
- Schedule output
- User notifications

### Formal Methods Testing

- Course existence
- Prerequisite satisfaction
- Minimum and maximum credit hours
- Scheduling conflicts
- Rejection of invalid schedules

### Boundary Testing

- Minimum credit-hour limit
- Maximum credit-hour limit
- Consecutive class meeting times

### Integration Testing

- AI-generated schedule verification
- Schedule revision using verification feedback
- Bounded revision attempts
- Malformed schedule handling
- Verifier failure handling

## Testing Assumptions

- All mandatory constraints not explicitly being tested are assumed
  to be satisfied.
- Initial tests will use a trusted synthetic course catalog.
- Expected results are defined before executing the tests.
- Optional preferences do not determine formal schedule validity.
- Automated testing supports but does not replace formal proofs
  of checker correctness.

## Test Results

Results from `uv run pytest` (run 2026-12-06, branch `ai-planner`). TC-01 to TC-10 and TC-14 run against both Victoria's Lean verifier and the Python reference checker. TC-11 to TC-13 and TC-16 use a scripted fake LLM so they are deterministic; TC-15 was also run live against `qwen3:8b` with `uv run pytest -m ollama`.

| Test ID | Expected Result | Actual Result | Status | Notes |
|---|---|---|---|---|
| TC-01 | Accept | Accepted | Pass | `test_verifier.py::test_concrete_cases[TC-01]`; passes on both the Lean verifier and the Python reference checker |
| TC-02 | Reject | Rejected: prereq (C103 requires C102) | Pass | `test_concrete_cases[TC-02]`; passes on both the Lean verifier and the Python reference checker |
| TC-03 | Reject | Rejected: time_conflict (C102-01/C106-01, M/W/F 10:00-10:30) | Pass | `test_concrete_cases[TC-03]`; passes on both the Lean verifier and the Python reference checker |
| TC-04 | Reject | Rejected: max_credits (15 > 12) | Pass | `test_concrete_cases[TC-04]`; passes on both the Lean verifier and the Python reference checker |
| TC-05 | Reject | Rejected: min_credits (3 < 6) | Pass | `test_concrete_cases[TC-05]`; passes on both the Lean verifier and the Python reference checker |
| TC-06 | Reject | Rejected: unknown_course (C999) | Pass | `test_concrete_cases[TC-06]`; Lean reports "unknown section ID"; the Python checker also reports min_credits (a nonexistent course adds no credits); passes on both |
| TC-07 | Accept | Accepted (12 credits) | Pass | `test_concrete_cases[TC-07]`; passes on both the Lean verifier and the Python reference checker |
| TC-08 | Accept | Accepted (6 credits) | Pass | `test_concrete_cases[TC-08]`; passes on both the Lean verifier and the Python reference checker |
| TC-09 | Accept | Accepted (14:30 end / 14:30 start) | Pass | `test_concrete_cases[TC-09]`; passes on both the Lean verifier and the Python reference checker |
| TC-10 | Reject | Rejected: prereq, time_conflict, max_credits | Pass | `test_concrete_cases[TC-10]`; passes on both the Lean verifier and the Python reference checker |
| TC-11 | Accept Valid Revision | Attempt 1 rejected, attempt 2 verified | Pass | `test_agent.py::test_tc11_revision_succeeds` (scripted LLM replies) |
| TC-12 | Safe Termination | No schedule after 3 attempts; student notified | Pass | `test_agent.py::test_tc12_impossible_request_literal` (31-33 credits) and `test_tc12_bounded` |
| TC-13 | Reject | Rejected as malformed, never verified | Pass | `test_agent.py::test_tc13_malformed`, `test_malformed_json_arguments` |
| TC-14 | Accept | Accepted with avoid-Friday unmet | Pass | `test_verifier.py::test_tc14_unmet_optional_preference_still_valid`; passes on both the Lean verifier and the Python reference checker |
| TC-15 | Process Inputs | Parsed C101, C104, C108; 6-12 credits; avoid F | Pass | `test_parse.py::test_parse_tc15` (scripted) and live `test_live.py::test_live_tc15` (qwen3:8b) |
| TC-16 | Safe Failure | Status error, no schedule shown as verified | Pass | `test_agent.py::test_tc16_verifier_error` |

## Use of AI

ChatGPT was used to assist with drafting and formatting the documentation and ensuring all relevant project requirements and testing considerations were included.

Claude Code (Claude Opus 5.5) was used to write the automated pytest tests for these scenarios and to fill in the Test Results table from the test run.
