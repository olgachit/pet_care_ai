
# Sprint 2 Backlog — PetCare AI

## 1. Sprint Information

| Field | Details |
|---|---|
| Project | PetCare AI |
| Course | Neural Networks Project — Metropolia University of Applied Sciences |
| Sprint | Sprint 2 |
| Start Date | 5 November 2026 |
| End Date | 18 November 2026 |
| Duration | 14 calendar days |
| Sprint Review Date | 18 November 2026 |
| Scrum Master | Twe He Gam Aung |
| Product Owner | Sandip Ranjit |
| Developers | Twe He Gam Aung, Sandip Ranjit, Dinal Maha Vidanelage, Olga Chitembo |

## 2. Sprint Goal

Extend the Sprint 1 PetCare AI prototype with an integrated MCP client/server workflow, additional user and pet management functionality, improved breed-data retrieval, and automated testing while preserving existing AI assistant capabilities, external API integrations, database functions, and the Streamlit interface.

The Sprint 2 increment focuses on:

- Integrating an MCP server and client into the existing AI assistant.
- Adding user authentication and persistent pet profiles.
- Improving pet compatibility search and nutrition functionality.
- Enhancing the Streamlit user interface.
- Optimizing breed-data retrieval through caching and background preloading.
- Supporting persistent conversations and tool execution history.
- Implementing automated unit and integration tests.
- Evaluating end-to-end assistant functionality.
- Comparing local Qwen and Groq-hosted Qwen configurations.

Image classification was initially selected as an optional feature and was not part of the core Sprint Goal.

## 3. Sprint 1 Baseline and Scope

Sprint 2 builds on the same application developed during Sprint 1.

The Sprint 1 foundation includes:

- A Qwen-powered AI assistant integrated with LangChain tools.
- Dog and cat breed information retrieved from external APIs.
- Basic breed recommendations and pet-care guidance.
- A Streamlit interface for user interaction.
- Existing service and tool-calling functionality.
- Initial database operations and assistant evaluation.

Sprint 2 extends these components rather than replacing them. Existing user workflows are included in regression evaluation to assess whether the new features affect earlier functionality.

The following technologies were outside the required Sprint 2 scope:

- Retrieval-Augmented Generation (RAG).
- Fine-tuning language models.
- Multi-agent architecture.
- Production deployment.
- Replacing every existing tool with an MCP implementation.

## 4. Scrum Team and Responsibilities

| Member | Role | Main Assigned Work |
|---|---|---|
| Twe He Gam Aung | Scrum Master / Developer | Sprint coordination; cards #4, #7, #8, #10, #11, #15, #16; optional #6 |
| Sandip Ranjit | Product Owner / Developer | Product priorities; cards #1, #2, #4, #7, #8, #12, #14, #16 |
| Dinal Maha Vidanelage | Developer | Cards #1, #2, #7, #13, #14 |
| Olga Chitembo | Developer | Cards #3, #5, #7, #9 |

All four members contributed to development, coordination, testing, and integration alongside their Scrum responsibilities.

## 5. Sprint Backlog

The backlog preserves the original card numbers and updated titles from Trello.

| Card | Trello Card Title | Assigned Member(s) | Priority | Outcome |
|---|---|---|---|---|
| #1 | User Profile / Authentication | Dinal, Sandip | Medium | Completed |
| #2 | Create pet profile | Dinal, Sandip | Medium | Completed |
| #3 | Implement pet compatibility search tool | Olga | Medium | Completed |
| #4 | Integrate external MCP server | Twe He Gam Aung, Sandip | Medium | Completed |
| #5 | Nutrition Calculator | Olga | Medium | Completed |
| #6 | Image Classification(optional) | Twe He Gam Aung | Optional | Deferred to Sprint 3 |
| #7 | End to End Testing | All members | Medium | Completed |
| #8 | Implement MCP for PetCare AI | Sandip, Twe He Gam Aung | High | Completed |
| #9 | UI update | Olga | Medium | Completed |
| #10 | Implement Caching Proxy for Breed Data | Twe He Gam Aung | High | Completed |
| #11 | Implement Background Preloading for Breed Data | Twe He Gam Aung | High | Completed |
| #12 | Store and Manage Conversation History | Sandip | Medium | Completed |
| #13 | Implement Unit Tests for Sprint 2 Features | Dinal | High | Completed |
| #14 | Compare Qwen Models (Local Model vs Groq) | Dinal, Sandip | Medium | Completed |
| #15 | Conduct Sprint Review and Retrospective | Twe He Gam Aung | Medium | Completed |
| #16 | Update Sprint 2 Documentation | Twe He Gam Aung, Sandip | Medium | Completed |

### Sprint Backlog Summary

| Status | Number of Cards |
|---|---:|
| Completed | 15 |
| Deferred | 1 |
| Total | 16 |

The completed status records the final sprint documentation outcome. Supporting implementation and verification evidence is listed separately.

Formal task estimates were not available in the supplied sprint records.

Card #6 was moved to the Trello **Blockers/limitations** list and deferred to Sprint 3.

## 6. Delivered Increment and Acceptance Evidence

| Workstream / Cards | Delivered Functionality | Supporting Evidence |
|---|---|---|
| User Accounts and Profiles — #1, #2 | Registered users, authentication, persistent sessions, pet profiles, and recommendation preferences | [Database Documentation](../DATABASE_DOCUMENTATION.md), [Unit Testing](SPRINT_2_UNIT_TESTING.md) |
| Pet Features and UI — #3, #5, #9 | Compatibility search, nutrition calculator, and Streamlit improvements | [Unit Testing](SPRINT_2_UNIT_TESTING.md) |
| MCP Integration — #4, #8 | Project MCP server/client, tool discovery, Groq agent integration, and trusted resource search | [MCP Integration](../MCP_INTEGRATION.md), [Unit Testing](SPRINT_2_UNIT_TESTING.md) |
| Performance — #10, #11 | Breed-data caching proxy and background preloading | [Caching Documentation](../CACHING_DOCUMENTATION.md) |
| Conversation History — #12 | Persistent conversations, messages, tool logs, and ownership checks | [Database Documentation](../DATABASE_DOCUMENTATION.md), [Database Testing](../DATABASE_TESTING.md) |
| End-to-End Testing — #7 | Sprint 1 regression scenarios, MCP success/failure evaluation, and Streamlit observation | [Sprint 2 Evaluation](SPRINT_2_EVALUATION.md) |
| Unit Testing — #13 | Automated tests for application functions and components | [Sprint 2 Unit Testing](SPRINT_2_UNIT_TESTING.md) |
| Model Comparison — #14 | Local Qwen and Groq-hosted Qwen evaluation across seven scenarios | [Sprint 2 Evaluation](SPRINT_2_EVALUATION.md) |
| Scrum and Documentation — #15, #16 | Sprint Review, Retrospective, and updated technical documentation | [Sprint 2 Review](SPRINT_2_REVIEW.md) |

### 6.1 MCP Implementation

PetCare AI implements its own MCP server using the Python MCP SDK and connects to it through LangChain's `MCPAdapter`.

The integration uses local `stdio` transport and supports asynchronous MCP tool execution through the existing Groq agent.

The MCP server exposes three tools:

| MCP Tool | Responsibility |
|---|---|
| `search_pets_mcp` | Searches dog and cat breeds using available filters |
| `get_breed_info_mcp` | Retrieves information about a specified breed |
| `search_pet_care_resources_mcp` | Searches approved external pet-care resources |

The `create_care_plan_tool` remains a local LangChain tool.

Tavily provides external resource search through the MCP-exposed resource tool. Tavily is an external search provider rather than an independent MCP server.

**Integrated workflow:**

Streamlit → Groq Agent → MCP Client → MCP Server → Application Services / External Resources → Tool Result → Assistant Response

The MCP server is started automatically when the application establishes an MCP session.

**Reference:** [MCP Integration Documentation](../MCP_INTEGRATION.md)

### 6.2 Database and User Management

The SQLite database supports seven principal entities:

1. `users`
2. `auth_sessions`
3. `pets`
4. `recommendation_profiles`
5. `conversations`
6. `messages`
7. `tool_execution_logs`

The database provides persistence for registered users and guest conversations, authentication sessions, saved pet information, and AI tool execution history.

The implementation includes foreign-key constraints, cascading deletion, access checks, and schema migration.

**References:**
- [Database Documentation](../DATABASE_DOCUMENTATION.md)
- [Database Testing](../DATABASE_TESTING.md)

### 6.3 Data Retrieval Optimization

Breed-data retrieval was extended through caching and background preloading.

These improvements support reuse of retrieved data and reduce unnecessary repeated requests while preserving the existing provider, mapper, and service architecture.

**Reference:** [Caching Documentation](../CACHING_DOCUMENTATION.md)

## 7. Scrum Coordination and Events

The team used Trello to organize the Sprint Backlog, track responsibilities, and maintain visibility of work progress.

Team coordination took place through Zoom meetings, daily WhatsApp communication, and project discussions during course sessions.

### Recorded Team Meetings

| Date | Communication |
|---|---|
| 6 November 2026 | Zoom team meeting |
| 8 November 2026 | Zoom team meeting |
| 10 November 2026 | Zoom team meeting |
| 14 November 2026 | Zoom team meeting |
| 17 November 2026 | Zoom team meeting |
| 18 November 2026 | Zoom team meeting |

The Scrum Master supported planning, coordination, blocker management, and preparation of sprint documentation.

The Product Owner maintained responsibility for product priorities and scope decisions.

The Sprint Review was scheduled for 18 November 2026.

## 8. Challenges, Blockers, and Scope Changes

| Challenge | Impact | Response |
|---|---|---|
| Shared code integration | Changes from multiple developers required coordination | Resolved integration issues through team communication |
| Growing data pipeline | Additional complexity in data retrieval and optimization | Extended existing services with caching and background preloading |
| MCP integration | Required asynchronous tool execution within the existing AI application | Integrated MCP sessions into the Groq agent workflow |
| Reduced development availability | Less capacity for optional development work | Deferred image classification to Sprint 3 |

### Deferred Feature — Card #6

Image classification was initially included as an optional Sprint 2 feature.

Due to the Scrum Master's illness and reduced availability during the sprint, the team prioritized mandatory Sprint 2 requirements and deferred image classification.

| Field | Details |
|---|---|
| Card | #6 — Image Classification(optional) |
| Assigned To | Twe He Gam Aung |
| Sprint 2 Outcome | Deferred |
| Trello List | Blockers/limitations |
| Reason | Reduced development capacity |
| Next Step | Reconsider during Sprint 3 Planning |

The deferral did not change the core Sprint 2 Goal.

## 9. Definition of Done

The team's Definition of Done requires:

- Implementation of the agreed functionality.
- Integration with the existing PetCare AI application.
- Appropriate input validation and error handling.
- Relevant testing and verification.
- Updated technical documentation.
- A working increment available for demonstration.
- Recorded acceptance evidence.

The completed backlog items are supported by implementation documentation, automated tests, or evaluation records.

The deferred image classification feature is excluded from the delivered Sprint 2 increment.

## 10. Testing and Evaluation Evidence

### 10.1 Automated Unit and Component Testing

The project-wide test suite was executed using:

```bash
python -m pytest -q --cov=src --cov=app --cov-report=term-missing
```

**Reported results:**

| Metric | Result |
|---|---|
| Tests Passed | 254 |
| Additional Subtests | 24 |
| Failed | 0 |
| Skipped | 0 |
| Code Coverage (`src/` and `app/`) | 72% |

Tests covered:

- Authentication and user registration.
- Database services and data integrity.
- Breed API providers, mapping, and filtering.
- Care-plan and nutrition calculations.
- MCP server/client connection and tool discovery.
- Mocked MCP integration and tool execution.
- Tavily resource-search validation.
- Streamlit pages and business logic.

The suite includes a real local MCP client/server connection test. Several external-service and integration paths use mocks to provide repeatable results.

The 72% coverage figure is partial coverage of the measured application code.

**Detailed evidence:** [Sprint 2 Unit Testing](SPRINT_2_UNIT_TESTING.md)

### 10.2 Database Testing

The database-specific test document reports:

| Test Category | Tests | Result |
|---|---:|---|
| Database Operations | 4 | Passed |
| Database Schema | 10 | Passed |
| Total | 14 | 14 Passed |

These results are documented separately and are not added to the 254-test total without confirming test overlap.

**Detailed evidence:** [Database Testing](../DATABASE_TESTING.md)

### 10.3 End-to-End Assistant Evaluation

The assistant evaluation examined complete request-to-answer behavior, including preserved Sprint 1 functionality and new MCP-enabled workflows.

| Evaluation Case | Observed Outcome | Result |
|---|---|---|
| Breed recommendation | Breed search executed; some recommendations lacked supporting records | Pass |
| Breed information | Requested breed details retrieved and matched the source record | Pass |
| Unknown breed | Assistant avoided inventing breed details but did not perform the expected lookup | Partial |
| Finnish dog welfare | MCP resource search retrieved official Finnish sources | Pass |
| Sweden legal search | MCP search returned an error; handling lacked sufficient detail | Partial |
| Care-plan generation | Existing care-plan tool returned a relevant checklist | Pass |
| Veterinary dental guidance | MCP resource search returned veterinary information | Pass |
| Streamlit GUI observation | Relevant answer and source links displayed without visible UI error | Pass |

**Groq assistant results:** 5 Pass, 2 Partial, 0 Fail across seven scenarios.

The Streamlit GUI observation was recorded separately as Pass.

The evaluation identified remaining limitations in response grounding, tool verification, and MCP error reporting.

**Detailed evidence:** [Sprint 2 Evaluation](SPRINT_2_EVALUATION.md)

### 10.4 Qwen Model Comparison

Two configurations were evaluated using the same seven questions:

- Groq-hosted `qwen/qwen3.8-27b`.
- Local `Qwen/Qwen3.5-4B` with 4-bit quantization on Google Colab.

| Metric | Groq-Hosted Qwen | Local Qwen |
|---|---|---|
| Scenarios | 7 | 7 |
| Passed | 5 | 6 |
| Partial | 2 | 1 |
| Failed | 0 | 0 |
| Tool Execution | MCP tools and local care-plan tool | Direct Python tools |
| Recorded Execution Time | Faster in all seven selected runs | Slower in all seven selected runs |

The configurations used different tool execution paths. The timing observations include tool and application overhead and do not represent controlled model-only benchmarks.

The recorded scenarios demonstrate strengths and limitations of both configurations without establishing general model reliability.

**Detailed evidence:** [Sprint 2 Evaluation](SPRINT_2_EVALUATION.md)

## 11. Sprint Outcome

Sprint 2 extended PetCare AI into a more integrated application with MCP-enabled tool execution, persistent user and pet data, enhanced application features, and optimized breed-data handling.

Of the 16 numbered Trello cards, 15 are recorded as completed and one optional feature was deferred to Sprint 3.

The automated testing report documents 254 passing tests and 72% code coverage.

End-to-end evaluation demonstrated successful breed retrieval, care-plan generation, and MCP-backed resource searches while identifying limitations in response grounding and failure handling.

The Sprint Review and Retrospective are documented separately.

## 12. Related Documentation

### Sprint 2 Documents

- [Sprint 2 Review and Retrospective](SPRINT_2_REVIEW.md)
- [Sprint 2 Evaluation](SPRINT_2_EVALUATION.md)
- [Sprint 2 Unit Testing](SPRINT_2_UNIT_TESTING.md)

### Technical Documentation

- [MCP Integration](../MCP_INTEGRATION.md)
- [Database Documentation](../DATABASE_DOCUMENTATION.md)
- [Database Testing](../DATABASE_TESTING.md)
- [Caching Documentation](../CACHING_DOCUMENTATION.md)
- [Authentication Documentation](../AUTHENTICATION_DOCUMENTATION.md)
- [Data Pipeline and Design Patterns](../DATA_PIPELINE_AND_DESIGN_PATTERNS.md)
- [Architecture](../ARCHITECTURE.md)
- [API Documentation](../API_DOCUMENTATION.md)
- [Setup Guide](../SETUP.md)

### Product Documentation

- [Product Backlog](../PRODUCT_BACKLOG.md)
- [Product Vision](../PRODUCT_VISION.md)
