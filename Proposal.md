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

The system combines an LLM-based planning pipeline with a formal verification component written in Lean 4. The course catalog is treated as trusted data, while AI-generated candidate schedules must be verified before being presented to the student.

```mermaid
flowchart TD
    A["Student Input: Academic Record and Preferences"]
    B["Streamlit User Interface"]
    C["Structured Input Parsing — Pydantic"]
    D["Python Planning Pipeline — Qwen3:8B via Ollama"]
    E["Embedding-Based Course Retrieval — Nomic Embed Text"]
    F["Trusted Synthetic Course Catalog"]
    G["Untrusted Candidate Schedule — JSON Section IDs"]
    H["Lean 4 Schedule Verifier"]
    I{"Verification Passed?"}
    J["Display Verified Schedule"]
    K["Identify Constraint Violations"]
    L{"Retry Limit Reached?"}
    M["Report No Verified Schedule Generated"]
    N["Handle Parsing or Verifier Error"]

    A --> B
    B --> C
    C --> D
    D -->|"Retrieval request"| E
    F --> E
    E -->|"Relevant section IDs and details"| D
    D -->|"Generate candidate"| G
    G --> H
    F --> H
    C -->|"Academic record and credit limits"| H
    H --> I
    I -->|"Yes"| J
    I -->|"No"| K
    K --> L
    L -->|"No: return feedback"| D
    L -->|"Yes"| M
    C -->|"Parsing failure"| N
    H -->|"Verifier failure"| N
    N --> M
```

## Architecture Components

- **User Interface:** Streamlit collects student information and displays verified schedules.
- **AI Component:** Qwen3:8B interprets student preferences and proposes candidate schedules.
- **Retrieval Component:** Nomic embeddings identify relevant courses from the trusted catalog.
- **Structured Data:** Pydantic validates structured inputs and model outputs.
- **Formal Methods Component:** Lean 4 verifies prerequisites, credit-hour limits, scheduling conflicts, duplicate courses, valid meeting times, and recognized section IDs.
- **Bounded Revision Loop:** Rejected candidates are returned to the LLM with constraint violations for revision within a limited number of attempts.
- **Failure Handling:** If no verified schedule can be generated, the system reports failure instead of returning an invalid schedule.

## Safety Property

Every schedule accepted by the formal verifier satisfies all modeled scheduling constraints, assuming the supplied catalog and student records are accurate.

## AI Usage Disclosure

ChatGPT assisted with updating and formatting the architecture diagram to reflect the implemented system components.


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

