# Concrete Test Inputs

## 1. Purpose

This document defines synthetic course data, student academic records, scheduling constraints, and candidate schedules to support automated testing of the AI College Course Planner.

The synthetic dataset allows system requirements to be tested independently before integration with the actual course catalog.

## 2. Synthetic Course Catalog

| Course ID | Course Name | Credits | Prerequisites | Days | Time |
|---|---|---:|---|---|---|
| C101 | Calculus I | 3 | None | MWF | 09:00-10:00 |
| C102 | Calculus II | 3 | C101 | MWF | 10:00-11:00 |
| C103 | Calculus III | 3 | C102 | MWF | 11:00-12:00 |
| C104 | Physics I | 3 | None | TTh | 09:00-10:30 |
| C105 | Physics II | 3 | C104 | TTh | 10:30-12:00 |
| C106 | Statics | 3 | C101 | MWF | 09:30-10:30 |
| C107 | Dynamics | 3 | C106 | TTh | 13:00-14:30 |
| C108 | Introduction to Programming | 3 | None | MWF | 13:00-14:00 |
| C109 | Engineering Design | 3 | C108 | TTh | 14:30-16:00 |
| C110 | Technical Communication | 3 | None | MWF | 14:00-15:00 |

## 3. Default Student Profile

Unless otherwise specified, each test uses the following student information:

| Parameter | Value |
|---|---|
| Student ID | S001 |
| Completed courses | C101, C104, C108 |
| Minimum credit hours | 6 |
| Maximum credit hours | 12 |
| Blocked times | None |
| Optional preferences | None |

## 4. Concrete Test Cases

### TC-01: Valid Schedule

- Completed courses: Default
- Candidate schedule: C102, C105, C109
- Total credits: 9
- Expected result: Accept
- Reason: All prerequisites, credit limits, and scheduling constraints are satisfied.

### TC-02: Missing Prerequisite

- Completed courses: Default
- Candidate schedule: C103, C105
- Total credits: 6
- Expected result: Reject
- Reason: C103 requires C102, which has not been completed.

### TC-03: Scheduling Conflict

- Completed courses: Default
- Candidate schedule: C102, C106
- Total credits: 6
- Expected result: Reject
- Reason: Both courses meet on MWF and overlap from 10:00 to 10:30.

### TC-04: Maximum Credit Hours Exceeded

- Completed courses: C101, C104, C106, C108
- Candidate schedule: C102, C105, C107, C109, C110
- Total credits: 15
- Expected result: Reject
- Reason: Total credit hours exceed the maximum of 12.

### TC-05: Minimum Credit Hours Not Met

- Completed courses: Default
- Candidate schedule: C102
- Total credits: 3
- Expected result: Reject
- Reason: Total credit hours are below the minimum of 6.

### TC-06: Nonexistent Course

- Completed courses: Default
- Candidate schedule: C102, C999
- Expected result: Reject
- Reason: C999 does not exist in the trusted course catalog.

### TC-07: Maximum Credit Hour Boundary

- Completed courses: Default
- Candidate schedule: C102, C105, C109, C110
- Total credits: 12
- Expected result: Accept
- Reason: Total credit hours equal the maximum permitted value.

### TC-08: Minimum Credit Hour Boundary

- Completed courses: Default
- Candidate schedule: C102, C105
- Total credits: 6
- Expected result: Accept
- Reason: Total credit hours equal the minimum permitted value.

### TC-09: Consecutive Nonoverlapping Courses

- Completed courses: C101, C104, C106, C108
- Candidate schedule: C107, C109
- Total credits: 6
- Expected result: Accept
- Reason: C107 ends at 14:30 and C109 begins at 14:30. Their meeting times do not overlap.

### TC-10: Multiple Constraint Violations

- Completed courses: Default
- Candidate schedule: C102, C103, C106, C107, C110
- Total credits: 15
- Expected result: Reject
- Reason: Missing prerequisites, overlapping meeting times, and excessive credit hours.

### TC-11: Successful Schedule Revision

- Completed courses: Default
- Initial candidate: C103, C105
- Initial expected result: Reject
- Revised candidate: C102, C105
- Revised expected result: Accept
- Reason: The revised schedule removes the course with an unmet prerequisite.

### TC-12: Impossible Schedule Request

- Completed courses: Default
- Minimum credit hours: 31
- Maximum credit hours: 33
- Expected result: No verified schedule generated
- Reason: The requested minimum exceeds the total available credits in the synthetic catalog.
- Additional check: The system terminates within the established retry limit.

### TC-13: Malformed Candidate Schedule

- Candidate input: `{"courses": 123}`
- Expected result: Reject
- Reason: The proposed course collection is not represented in the expected list format.
- Note: Update this input to match the implemented schema.

### TC-14: Unsatisfied Optional Preference

- Completed courses: Default
- Optional preference: Avoid Friday classes
- Candidate schedule: C102, C105
- Total credits: 6
- Expected result: Accept
- Reason: Mandatory constraints are satisfied, although the optional preference is not satisfied.

### TC-15: Student Input Processing

- Student request: "I have completed Calculus I, Physics I, and Introduction to Programming. I want to take between 6 and 12 credit hours and prefer not to have Friday classes."
- Expected completed courses: C101, C104, C108
- Expected minimum credits: 6
- Expected maximum credits: 12
- Expected optional preference: Avoid Friday classes
- Expected result: Student information is correctly processed.

### TC-16: Verifier Failure

- Completed courses: Default
- Candidate schedule: C102, C105
- Simulated condition: Verifier returns an error or fails to respond.
- Expected result: No schedule is presented as verified.
- Reason: The application must not treat a verifier failure as successful verification.

## 5. Testing Assumptions

- The synthetic course catalog is treated as trusted information.
- Prerequisites must be completed before enrollment.
- Credit-hour boundaries are inclusive.
- Consecutive courses with identical ending and starting times do not overlap.
- Optional preferences do not determine formal schedule validity.
- Candidate schedules are treated as untrusted information.
- Course IDs, input formats, and function interfaces will be updated to match the final implementation.
- Expected results are defined before testing and do not represent actual test outcomes.
- TC-11 uses a controlled revised candidate to test the revision workflow and does not assume that the LLM will always generate a successful revision.

## 6. Use of AI

ChatGPT was used to assist with generating synthetic course data, drafting and formatting concrete test inputs, and identifying relevant testing considerations and expected outcomes.
