# Final Project Proposal: COE 379L Group 5

**By:** Dilynn Derden, Evan Kuo, Victoria Zhang, and Nick Straub

## Introduction and Problem Statement

The goal of this project is to make planning a college semester easy by developing a course planning assistant that generates personalized schedules based on a student's academic progress, degree requirements, and course preferences for a given semester. The system will use an LLM to interpret student inputs and recommend potential course schedules. These recommendations will then be evaluated by a Formal Methods component that verifies the proposed schedule satisfies predefined constraints, including prerequisite requirements, maximum and minimum credit hours, and scheduling conflicts.

## Data Sources

- **UT Course Schedule**
  - Collect course numbers, descriptions, prerequisites, and credit hours to establish requirements and provide class details
- **UT Registration Plus**
  - Provide a template for course planning and tool calls
  - <https://github.com/Longhorn-Developers/UT-Registration-Plus>

## Proposed Methods and Technologies

- To gather data on the UT courses, we plan to implement a web scraping tool to pull all the courses off the UT Course Schedule page in addition to the course times, locations, descriptions, etc.
- We will build a simple application that can take input from the user on what they need in a course schedule and output some options for possible schedules that might fit their criteria

## AI/ML and Formal Methods Components

- **AI/ML Components:** The core AI component is an LLM-based planning agent that turns a student's free-text request and academic record into candidate semester schedules. The LLM first parses the request into structured preferences (credit range, blocked times, topic interests). It then retrieves eligible courses from the scraped catalog using embedding-based search over course descriptions, and selects courses by ID through tool calls so it cannot invent classes. Each candidate schedule is passed to the Formal Methods verifier. If a constraint is violated, the verifier's counterexample is returned to the LLM, which revises the schedule for a bounded number of rounds. We will evaluate the system against an LLM-only baseline on student test scenarios, measuring schedule validity, rate of hallucinated courses, and preference satisfaction.
- **Formal Methods Components:** Verifies that a given schedule is valid if prerequisites are fulfilled, the credit hours fall within given bounds, and there are no scheduling conflicts.
  - E.g. (Safety Property): A schedule will only be considered valid if and only if all prerequisites are complete, the total credit hours for the semester are less than or equal to the maximum required hours and greater than or equal to the minimum required hours, and there are no overlapping class times.

## Architecture Diagram
## System Architecture

```mermaid
flowchart TD
    A[Student input: academic record and preferences] --> B[LLM planning agent]
    C[Trusted course catalog: synthetic or permitted UT data] --> D[Embedding-based course retrieval]
    B -->|Course search tool calls| D
    D -->|Matching course IDs and details| B
    B --> E[Untrusted candidate schedule: structured JSON and course IDs]
    E --> F[Formal Methods verifier]
    C --> F
    A -->|Trusted academic record and credit limits| F
    F --> G{Verification passed?}
    G -->|Yes| H[Display verified schedule in user interface]
    G -->|No| I[Identify constraint violations]
    I --> J{Retry limit reached?}
    J -->|No: return feedback| B
    J -->|Yes| K[Report that no verified schedule was generated]
    F -->|Parsing error or verifier failure| K
```

## Expected Deliverables

- Data Collection
- AI Course Planning System
- Formal Methods Verification Program
- User Interface
- Testing and Evaluation Results

## Team Member Responsibilities

**Evan Kuo (Computer Science):**

- Develop the AI/ML component using an LLM to interpret student inputs and preferences, process student inputs and course preferences, generate personalized course recommendations, and assist with the application's user interface.

**Victoria Zhang (Computer Science):**

- Develop the Formal Methods component, implement prerequisite verification, verify credit-hour limits and scheduling conflicts, and develop automated tests for formal verification.

**Nick Straub (Electrical & Computer Engineering):**

- Develop the UT course web scraper, collect and organize course information, implement schedule-generation and filtering logic, and integrate course data with the application.

**Dilynn Derden (Aerospace Engineering):**

- Define system requirements, develop student test scenarios, write automated tests using pytest, evaluate generated schedules for accuracy, and conduct usability testing and document results.

**Shared Responsibilities (All Four Members):**

- Initial project proposal, system integration and debugging, GitHub documentation, final report, presentation slides and live Q&A.

