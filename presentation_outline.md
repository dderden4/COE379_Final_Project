
# Final Project Presentation Outline

**Project:** AI College Course Planner  
**Course:** COE 379L - Software Design for Responsible Intelligent Systems  
**Group:** 5  
**Presentation Date:** December 7, 2026  
**Presentation Duration:** Maximum 10 minutes  
**Q&A Duration:** 20 minutes  

## 1. Presentation Schedule

| Slide | Title | Speaker | Time |
|---|---|---|---|
| 1 | AI College Course Planner | Dilynn | 0:15 |
| 2 | Problem Statement and Objectives | Dilynn | 0:45 |
| 3 | System Architecture | Nick | 0:45 |
| 4 | Data Collection and Processing | Nick | 1:00 |
| 5 | AI/ML Component | Evan | 1:15 |
| 6 | Agentic Workflow | Evan | 1:00 |
| 7 | Formal Methods Component | Victoria | 1:15 |
| 8 | Formal Guarantees | Victoria | 1:00 |
| 9 | System Demonstration | Nick | 0:30 |
| 10 | Testing, Evaluation, and Conclusion | Dilynn | 1:15 |
| | **Total** | | **9:00** |

## 2. Slide Content

### Slide 1: AI College Course Planner

**Speaker:** Dilynn

- Project title
- Course and group number
- Team member names

### Slide 2: Problem Statement and Objectives

**Speaker:** Dilynn

- Challenges associated with manual course planning
- Limitations of using an LLM alone
- Personalized course schedule generation
- Formal verification of academic and scheduling constraints
- Project objectives

### Slide 3: System Architecture

**Speaker:** Nick

- Overall system architecture diagram
- Interaction between system components
- Trusted and untrusted information
- AI and Formal Methods integration
- Verification feedback loop

### Slide 4: Data Collection and Processing

**Speaker:** Nick

- UT course data source
- PDF data extraction
- Data transformation and organization
- Course IDs, prerequisites, credit hours, and meeting times
- Trusted catalog assumption
- Data limitations and source attribution

### Slide 5: AI/ML Component

**Speaker:** Evan

- Purpose of the LLM
- Selected model and technologies
- Student input and preference processing
- Embedding-based course retrieval
- Retrieval-Augmented Generation (RAG)
- Structured candidate schedule generation

### Slide 6: Agentic Workflow

**Speaker:** Evan

- Student request interpretation
- Relevant course retrieval
- Candidate schedule generation
- Submission to the formal verifier
- Verification feedback and schedule revision
- Bounded retry mechanism

### Slide 7: Formal Methods Component

**Speaker:** Victoria

- Formal specification of a valid schedule
- Lean implementation
- Course existence verification
- Prerequisite verification
- Minimum and maximum credit hour verification
- Scheduling conflict verification

### Slide 8: Formal Guarantees

**Speaker:** Victoria

- Formal propositions
- Executable verification component
- Correctness theorems and proof status
- Safety properties
- Trusted assumptions
- Limitations of formal verification

### Slide 9: System Demonstration

**Speaker:** Nick

- Example student request
- Generated candidate schedule
- Verification outcome
- Final application output
- Application screenshots or prepared demonstration

### Slide 10: Testing, Evaluation, and Conclusion

**Speaker:** Dilynn

- System requirements
- Testing methodology
- Representative valid and invalid test scenarios
- Automated pytest results
- LLM-only versus AI + FM comparison
- Key findings
- System limitations and conclusions

## 3. Speaking Time Distribution

| Team Member | Speaking Time |
|---|---|
| Dilynn | 2:15 |
| Nick | 2:15 |
| Evan | 2:15 |
| Victoria | 2:15 |
| **Total** | **9:00** |

One additional minute is reserved for speaker transitions and unexpected delays.

## 4. Presentation Preparation

- Complete individual slide content.
- Update the architecture diagram to reflect the final implementation.
- Include representative code snippets where appropriate.
- Include actual testing and evaluation results.
- Prepare application screenshots or a demonstration.
- Verify that all technical claims reflect the implemented system.
- Commit current project assets to GitHub before the presentation.
- Conduct a timed group rehearsal.
- Ensure every team member understands the entire system.

## 5. Internal Deadlines

| Deadline | Task |
|---|---|
| Saturday, December 5 - Night | Complete individual code components |
| Sunday, December 6 | System integration and testing |
| Sunday, December 6 | Complete evaluation and document results |
| Sunday, December 6 | Finalize presentation slides |
| Sunday, December 6 - Night | Group presentation rehearsal |
| Monday, December 7 | Final presentation and Q&A |

## 6. Presentation Considerations

- The presentation must not exceed 10 minutes.
- All four team members must participate.
- Prioritize technical concepts and implementation over background information.
- Clearly distinguish formal guarantees from empirical testing results.
- Do not present unimplemented features or unproven properties as completed work.
- Prepare for questions about all system components, regardless of individual responsibilities.
- Use prepared screenshots or a demonstration to minimize technical delays.

## 7. Use of AI

ChatGPT was used to assist with drafting and formatting the presentation outline, organizing slide content, and distributing presentation time among team members.
