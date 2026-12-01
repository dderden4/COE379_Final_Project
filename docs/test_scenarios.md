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

Test results will be recorded following system implementation
and integration.

| Test ID | Expected Result | Actual Result | Status | Notes |
|---|---|---|---|---|
| TC-01 | Accept | TBD | Not Run | |
| TC-02 | Reject | TBD | Not Run | |
| TC-03 | Reject | TBD | Not Run | |
| TC-04 | Reject | TBD | Not Run | |
| TC-05 | Reject | TBD | Not Run | |
| TC-06 | Reject | TBD | Not Run | |
| TC-07 | Accept | TBD | Not Run | |
| TC-08 | Accept | TBD | Not Run | |
| TC-09 | Accept | TBD | Not Run | |
| TC-10 | Reject | TBD | Not Run | |
| TC-11 | Accept Valid Revision | TBD | Not Run | |
| TC-12 | Safe Termination | TBD | Not Run | |
| TC-13 | Reject | TBD | Not Run | |
| TC-14 | Accept | TBD | Not Run | |
| TC-15 | Process Inputs | TBD | Not Run | |
| TC-16 | Safe Failure | TBD | Not Run | |

## Use of AI

ChatGPT was used to assist with drafting and formatting the documentation and ensuring all relevant project requirements and testing considerations were included.
