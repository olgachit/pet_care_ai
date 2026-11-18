
# PetCare AI — Product Backlog

## 1. Product Goal

Help current and prospective pet owners make informed, responsible decisions and access useful pet-care information through an AI-assisted application.

PetCare AI supports dog and cat breed exploration, lifestyle-based recommendations, pet profiles, and general care guidance.

The product uses AI tools, external APIs, and structured data to provide relevant information while encouraging responsible pet ownership.

## 2. Product Backlog Overview

The Product Backlog is a continuously updated list of features, improvements, and technical requirements for PetCare AI.

It is maintained throughout the project and refined based on:

- Sprint Planning and Review outcomes.
- User and stakeholder feedback.
- Technical implementation results.
- Testing and model evaluation findings.
- Changes in product priorities.

### Status Definitions

| Status | Meaning |
|---|---|
| Implemented | Feature has been implemented with supporting evidence |
| Partial | Functionality exists but further improvement or verification is required |
| Planned | Selected or proposed for future development |
| Future | Considered for a later project iteration |

## 3. Product Backlog

### 3.1 Core Product Features

| ID | User Story | Priority | Status |
|---|---|---|---|
| PB-01 | As a prospective pet owner, I want to explore dog and cat breeds so that I can learn about suitable pets. | High | Implemented |
| PB-02 | As a prospective pet owner, I want to receive breed suggestions based on my lifestyle and preferences so that I can make a more informed choice. | High | Implemented |
| PB-03 | As a user, I want to view breed information from external APIs so that I can compare available details. | High | Implemented |
| PB-04 | As a user, I want to create and save a pet profile so that I can keep relevant information about my pet. | High | Implemented |
| PB-05 | As a user, I want to create a pet profile through a conversation with the AI assistant so that entering information is easier. | Medium | Planned |
| PB-06 | As a pet owner, I want to ask the AI assistant general dog and cat care questions so that I can find helpful care information. | High | Implemented |
| PB-07 | As a user, I want the AI assistant to retrieve breed information from the APIs so that its answers are based on available data. | High | Implemented |
| PB-08 | As a pet owner, I want the AI assistant to retrieve my saved pet profile so that its answers can consider my pet's information. | High | Partial |
| PB-09 | As a pet owner, I want basic care checklists for dogs and cats so that I can review common care responsibilities. | Medium | Implemented |
| PB-10 | As a user, I want missing or unavailable information to be clearly identified so that the application does not present guesses as facts. | High | Partial |
| PB-11 | As a user, I want a simple interface for exploring breeds, managing profiles, and asking questions so that I can use the application easily. | High | Implemented |
| PB-12 | As a user, I want the application to explain that recommendations are guidance rather than guarantees so that I can make my own responsible decision. | Medium | Partial |
| PB-13 | As a pet owner, I want more personalized care guidance based on my pet's profile so that the information is more relevant to my situation. | Medium | Future |
| PB-14 | As a user, I want additional trusted care information sources to be available so that answers can cover more topics and provide stronger support. | Medium | Implemented |
| PB-15 | As a user, I want additional tools such as care calculators or reminders so that I can better organize my pet's care. | Low | Partial |
| PB-16 | As a developer, I want to evaluate alternative or additional AI approaches so that I can assess whether they improve the application. | Low | Implemented |

### 3.2 Sprint 2 Technical and Functional Additions

| ID | User Story | Priority | Status |
|---|---|---|---|
| PB-17 | As a user, I want the AI assistant to access relevant tools through MCP so that it can retrieve information using an integrated and reusable tool interface. | High | Implemented |
| PB-18 | As a user, I want my conversations and messages to be saved so that I can access previous interactions. | High | Implemented |
| PB-19 | As a registered user, I want secure authentication and persistent login sessions so that I can manage my account and saved information. | High | Implemented |
| PB-20 | As a user, I want breed information to load efficiently so that I can explore breeds without unnecessary repeated data requests. | High | Implemented |
| PB-21 | As a developer, I want automated tests for application functions and integrations so that I can identify defects and verify expected behavior. | High | Implemented |

### 3.3 Future Development and Improvements

| ID | User Story | Priority | Status |
|---|---|---|---|
| PB-22 | As a user, I want answers supported by a relevant knowledge base using RAG so that I can receive more accurate and verifiable pet-care information. | High | Planned |
| PB-23 | As a developer, I want to explore fine-tuning a language model for pet-care tasks so that I can evaluate improvements in domain-specific performance. | Medium | Planned |
| PB-24 | As a user, I want to upload an image of a pet for classification so that I can receive information about the animal. | Medium | Planned |
| PB-25 | As a user, I want AI responses to remain consistent with retrieved information so that I can trust the supporting evidence. | High | Planned |
| PB-26 | As a user, I want clearer error messages when tools or external services fail so that I understand when information is unavailable. | High | Planned |
| PB-27 | As a developer, I want broader end-to-end and regression testing so that I can detect problems after adding new features. | High | Planned |

## 4. Sprint Development History

### Sprint 1 — Initial Prototype

Sprint 1 established the foundation of PetCare AI, including:

- Qwen-based AI assistant.
- Dog and cat breed information retrieval.
- Basic breed recommendations.
- Pet-care guidance and checklists.
- Initial Streamlit interface.
- Application services and LangChain tools.
- Initial testing and model evaluation.

**References:**
- [Sprint 1 Backlog](sprint_01/SPRINT_1_BACKLOG.md)
- [Sprint 1 Model Evaluation](sprint_01/MODEL_EVALUATION.md)

### Sprint 2 — Integrated Application

**Period:** 5–18 November 2026

Sprint 2 extended the existing application with:

- MCP server and client integration.
- Additional pet compatibility and nutrition features.
- User authentication and persistent pet profiles.
- Expanded SQLite database functionality.
- Conversation history management.
- Caching and background preloading.
- Automated unit and component testing.
- End-to-end assistant evaluation.
- Local Qwen and Groq model comparison.

**Sprint Backlog Outcome:**
- 15 numbered Trello cards recorded as completed.
- 1 optional feature deferred to Sprint 3.

**Testing Evidence:**
- 254 automated tests passed.
- 24 additional subtests.
- 0 failed tests.
- 72% code coverage across `src/` and `app/`.

**Assistant Evaluation:**
- Groq Qwen: 5 Pass, 2 Partial, 0 Fail.
- Local Qwen: 6 Pass, 1 Partial, 0 Fail.

These assistant results describe seven evaluated scenarios per model and do not represent general model reliability.

**References:**
- [Sprint 2 Backlog](sprint_02/SPRINT_2_BACKLOG.md)
- [Sprint 2 Review and Retrospective](sprint_02/SPRINT_2_REVIEW_and_RETROSPECTIVE.md)
- [Sprint 2 Evaluation](sprint_02/SPRINT_2_EVALUATION.md)
- [Sprint 2 Unit Testing](sprint_02/SPRINT_2_UNIT_TESTING.md)

## 5. Sprint 2 Review Findings and Backlog Refinement

The Sprint 2 evaluation demonstrated functioning breed search, breed information retrieval, care-plan generation, and MCP-backed resource searches.

However, the evaluation also identified areas requiring improvement.

| Finding | Backlog Action | Related Item |
|---|---|---|
| Some recommendations contained details not supported by retrieved records | Improve response grounding and source verification | PB-25 |
| Unknown-breed requests did not always trigger the expected verification tool | Improve tool-selection and verification behavior | PB-10, PB-25 |
| MCP error messages were sometimes unclear | Improve error propagation and reporting | PB-26 |
| Automated tests do not fully establish live assistant reliability | Expand end-to-end and regression testing | PB-27 |
| Image classification was not completed in Sprint 2 | Carry forward for Sprint 3 consideration | PB-24 |

These findings inform future priorities without changing the completed Sprint 2 implementation record.

## 6. Sprint 3 Planning Priorities

The proposed next development areas are:

### 6.1 Retrieval-Augmented Generation (RAG)

Introduce retrieval from a structured pet-care knowledge base to improve answer grounding and access to relevant supporting information.

### 6.2 Model Fine-Tuning

Investigate whether fine-tuning can improve model behavior for selected pet-care tasks.

Evaluation should compare the fine-tuned model against the existing baseline before adopting it.

### 6.3 Image Classification

Reconsider the optional image classification feature initially planned during Sprint 2.

This item corresponds to Trello Card #6, `Image Classification(optional)`, which was deferred due to reduced development capacity.

### 6.4 Reliability and Testing

Improve:

- Source verification and answer grounding.
- Tool selection and error handling.
- MCP failure reporting.
- Automated end-to-end evaluation.
- Regression testing across application updates.

Sprint 3 scope and final priorities will be confirmed during Sprint Planning.

## 7. Product Backlog Management

The Product Owner is responsible for ordering and refining the Product Backlog.

The Scrum Master supports the Scrum process and makes impediments visible.

Developers contribute technical knowledge, estimates, dependencies, and implementation feedback during backlog refinement and Sprint Planning.

Backlog priorities and estimates may be adjusted as the team learns more about technical feasibility, user needs, and product value.

A feature recorded as Implemented may still require further refinement when evaluation reveals limitations.

## 8. Product Constraints and Responsible Use

- PetCare AI currently focuses on dogs and cats.
- Breed data depends on the availability and quality of external APIs.
- Recommendations are guidance rather than guaranteed suitability.
- AI-generated information should be checked against retrieved sources.
- PetCare AI does not replace professional veterinary advice.
- User information and API credentials must be handled appropriately.
- Future AI features should be assessed for accuracy, safety, and maintainability.

## 9. Related Documentation

### Scrum Artifacts

- [Sprint 1 Backlog](sprint_01/SPRINT_1_BACKLOG.md)
- [Sprint 2 Backlog](sprint_02/SPRINT_2_BACKLOG.md)
- [Sprint 2 Review and Retrospective](sprint_02/SPRINT_2_REVIEW_and_RETROSPECTIVE.md)
- [Sprint 2 Evaluation](sprint_02/SPRINT_2_EVALUATION.md)
- [Sprint 2 Unit Testing](sprint_02/SPRINT_2_UNIT_TESTING.md)

### Technical Documentation

- [Architecture](ARCHITECTURE.md)
- [MCP Integration](MCP_INTEGRATION.md)
- [Database Documentation](DATABASE_DOCUMENTATION.md)
- [Database Testing](DATABASE_TESTING.md)
- [Authentication Documentation](AUTHENTICATION_DOCUMENTATION.md)
- [Caching Documentation](CACHING_DOCUMENTATION.md)
- [Data Pipeline and Design Patterns](DATA_PIPELINE_AND_DESIGN_PATTERNS.md)
- [API Documentation](API_DOCUMENTATION.md)
- [Setup Guide](SETUP.md)

### Product Documentation

- [Product Vision](PRODUCT_VISION.md)
