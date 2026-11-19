
# Sprint 2 Backlog — PetCare AI

## 1. Sprint Information

| Field | Details |
|---|---|
| Project | PetCare AI |
| Course | Neural Networks — Metropolia University of Applied Sciences |
| Sprint | Sprint 2 |
| Start Date | 5 November 2026 |
| End Date | 18 November 2026 |
| Sprint Review | 18 November 2026 |
| Scrum Master | Twe He Gam Aung |
| Product Owner | Sandip Ranjit |
| Developers | Twe He Gam Aung, Sandip Ranjit, Dinal Maha Vidanelage, Olga Chitembo |

## 2. Sprint Goal

Extend the Sprint 1 PetCare AI prototype with an integrated MCP client/server workflow, additional user and pet management functionality, improved breed-data retrieval, and automated testing while preserving existing AI assistant capabilities, external API integrations, database functions, and the Streamlit interface.

The Sprint 2 increment focuses on:

- Integrating an MCP server and client into the AI assistant.
- Adding user authentication and persistent pet profiles.
- Improving pet compatibility search and nutrition functionality.
- Enhancing the Streamlit interface.
- Optimizing breed-data retrieval through caching and background preloading.
- Supporting persistent conversations and tool execution history.
- Implementing automated unit and integration tests.
- Evaluating end-to-end assistant functionality.
- Comparing local Qwen and Groq-hosted Qwen using equivalent prompts and tools.

Image classification was an optional feature and was not part of the core Sprint Goal.

## 3. Sprint 1 Baseline and Scope

Sprint 2 builds on the application developed during Sprint 1.

The Sprint 1 foundation includes:

- A Qwen-powered AI assistant integrated with LangChain tools.
- Dog and cat breed information retrieved from external APIs.
- Basic breed recommendations and pet-care guidance.
- A Streamlit interface.
- Existing application services and tool-calling functionality.
- Initial database operations and assistant evaluation.

Sprint 2 extends these components rather than replacing them.

Retrieval-Augmented Generation (RAG), model fine-tuning, multi-agent architecture, and production deployment were outside the required Sprint 2 scope.

## 4. Scrum Team and Responsibilities

| Member | Role | Main Assigned Work |
|---|---|---|
| Twe He Gam Aung | Scrum Master / Developer | Sprint coordination; cards #4, #7, #8, #10, #11, #15, #16; optional #6 |
| Sandip Ranjit | Product Owner / Developer | Product priorities; cards #1, #2, #4, #7, #8, #12, #14, #16 |
| Dinal Maha Vidanelage | Developer | Cards #1, #2, #7, #13, #14 |
| Olga Chitembo | Developer | Cards #3, #5, #7, #9 |

All members contributed to development, coordination, and testing.

## 5. Sprint Backlog

| Card | Trello Card Title | Assigned Member(s) | Priority | Outcome |
|---|---|---|---|---|
| #1 | User Profile / Authentication | Dinal, Sandip | Medium | Completed |
| #2 | Create pet profile | Dinal, Sandip | Not recorded | Completed |
| #3 | Implement pet compatibility search tool | Olga | Medium | Completed |
| #4 | Integrate external MCP server | Twe He Gam Aung, Sandip | Medium | Completed |
| #5 | Nutrition Calculator | Olga | Not recorded | Completed |
| #6 | Image Classification(optional) | Twe He Gam Aung | Optional | Deferred to Sprint 3 |
| #7 | End to End Testing | All members | Medium | Completed |
| #8 | Implement MCP for PetCare AI | Sandip, Twe He Gam Aung | High | Completed |
| #9 | UI update | Olga | Not recorded | Completed |
| #10 | Implement Caching Proxy for Breed Data | Twe He Gam Aung | High | Completed |
| #11 | Implement Background Preloading for Breed Data | Twe He Gam Aung | High | Completed |
| #12 | Store and Manage Conversation History | Sandip | Medium | Completed |
| #13 | Implement Unit Tests for Sprint 2 Features | Dinal | High | Completed |
| #14 | Compare Qwen Models (Local Model vs Groq) | Dinal, Sandip | Medium | Completed |
| #15 | Conduct Sprint Review and Retrospective | Twe He Gam Aung | Medium | Completed |
| #16 | Update Sprint 2 Documentation | Twe He Gam Aung, Sandip | Medium | Completed |

### Sprint Backlog Summary

| Status | Cards |
|---|---:|
| Completed | 15 |
| Deferred | 1 |
| Total | 16 |

Completed status reflects the final sprint documentation record. Verification evidence is documented separately.

Card #6 was moved to Trello's Blockers/limitations list and deferred to Sprint 3.

Formal task estimates were not available in the supplied sprint records.

## 6. Delivered Increment and Acceptance Evidence

| Workstream / Cards | Delivered Functionality | Supporting Evidence |
|---|---|---|
| Accounts and Profiles — #1, #2 | Authentication, persistent sessions, pet profiles, and preferences | [Database Documentation](../DATABASE_DOCUMENTATION.md), [Unit Testing](SPRINT_2_UNIT_TESTING.md) |
| Pet Features and UI — #3, #5, #9 | Compatibility search, nutrition calculator, and Streamlit improvements | [Unit Testing](SPRINT_2_UNIT_TESTING.md) |
| MCP Integration — #4, #8 | MCP server/client, tool discovery, agent integration, and resource search | [MCP Integration](../MCP_INTEGRATION.md), [Evaluation](SPRINT_2_EVALUATION.md) |
| Performance — #10, #11 | Breed-data caching and background preloading | [Caching Documentation](../CACHING_DOCUMENTATION.md) |
| Conversation History — #12 | Persistent conversations, messages, and tool logs | [Database Documentation](../DATABASE_DOCUMENTATION.md), [Database Testing](../DATABASE_TESTING.md) |
| End-to-End Testing — #7 | Seven shared evaluation scenarios for both models, including MCP success and failure cases | [Sprint 2 Evaluation](SPRINT_2_EVALUATION.md) |
| Unit Testing — #13 | Automated function and component tests | [Sprint 2 Unit Testing](SPRINT_2_UNIT_TESTING.md) |
| Model Comparison — #14 | Local and hosted Qwen comparison using the same MCP tool registry | [Sprint 2 Evaluation](SPRINT_2_EVALUATION.md) |
| Scrum and Documentation — #15, #16 | Sprint Review, Retrospective, and documentation | [Sprint 2 Review](SPRINT_2_REVIEW_and_RETROSPECTIVE.md) |

### 6.1 MCP Implementation

PetCare AI implements a project-owned MCP server using the Python MCP SDK and connects to it through LangChain's `MCPAdapter`.

The integration uses local `stdio` transport.

The server exposes three tools:

| MCP Tool | Responsibility |
|---|---|
| `search_pets_mcp` | Search dog and cat breeds |
| `get_breed_info_mcp` | Retrieve information about a selected breed |
| `search_pet_care_resources_mcp` | Search approved external pet-care resources |

The `create_care_plan_tool` remains a regular Python application tool.

Tavily provides external resource search through an MCP-exposed tool; it is not an independent MCP server.

**Integrated application workflow:**

Streamlit → AI Agent → MCP Client → MCP Server → Application Services / External Resources → Tool Result → Assistant Response

The MCP server is started automatically when the application establishes an MCP session.

**Model Evaluation Configuration:**

Both local Qwen and Groq-hosted Qwen were evaluated using:

- The same system prompt.
- The same seven questions.
- The same three MCP tools.
- The same Python care-plan tool.
- A shared MCP adapter and server.

The local model was adapted to invoke MCP tools rather than using direct Python alternatives for the three MCP operations.

**Reference:** [MCP Integration](../MCP_INTEGRATION.md)

### 6.2 Database and User Management

SQLite supports seven main entities:

1. `users`
2. `auth_sessions`
3. `pets`
4. `recommendation_profiles`
5. `conversations`
6. `messages`
7. `tool_execution_logs`

The implementation supports user authentication, pet profiles, conversation persistence, ownership checks, and tool execution history.

**References:**
- [Database Documentation](../DATABASE_DOCUMENTATION.md)
- [Database Testing](../DATABASE_TESTING.md)

### 6.3 Data Retrieval Optimization

The breed-data pipeline was extended with caching and background preloading.

These improvements reduce unnecessary repeated data retrieval while preserving the provider, mapper, and service architecture.

**Reference:** [Caching Documentation](../CACHING_DOCUMENTATION.md)

## 7. Scrum Coordination

The team coordinated development through Zoom meetings, daily WhatsApp communication, and course project sessions.

| Date | Meeting |
|---|---|
| 6 November 2026 | Zoom team meeting |
| 8 November 2026 | Zoom team meeting |
| 10 November 2026 | Zoom team meeting |
| 14 November 2026 | Zoom team meeting |
| 17 November 2026 | Zoom team meeting |
| 18 November 2026 | Zoom team meeting |

Trello was used to organize tasks and track progress.

The Scrum Master coordinated sprint activities and documentation. The Product Owner maintained responsibility for product priorities and scope decisions.

## 8. Challenges and Scope Changes

| Challenge | Impact | Response |
|---|---|---|
| Growing codebase | Additional coordination between application components | Improved integration and communication |
| Breed-data pipeline complexity | More preparation and optimization work | Introduced caching and background preloading |
| MCP integration | Asynchronous tool execution had to work with the existing assistant | Integrated MCP sessions into the agent workflow |
| Reduced development availability | Less capacity for optional work | Deferred image classification to Sprint 3 |

### Deferred Feature

Card #6 — `Image Classification(optional)` was initially selected as an optional Sprint 2 feature.

Due to reduced development capacity resulting from the Scrum Master's illness, the team prioritized the core Sprint Goal and deferred this feature.

The card was moved to the Blockers/limitations list and will be reconsidered during Sprint 3 Planning.

## 9. Definition of Done

A backlog item satisfies the team's Definition of Done when:

- The agreed functionality is implemented.
- The feature is integrated into the application.
- Appropriate validation and error handling are provided.
- Relevant tests or verification are completed.
- Documentation is updated.
- The working functionality is available for demonstration.
- Evidence can be traced to the implementation, tests, or review records.

The deferred image classification feature is excluded from the completed increment.

## 10. Testing and Evaluation Evidence

### 10.1 Automated Unit and Component Testing

The project-wide test suite was executed using:

```bash
python -m pytest -q --cov=src --cov=app --cov-report=term-missing
```

| Metric | Reported Result |
|---|---|
| Tests Passed | 254 |
| Additional Subtests | 24 |
| Failed | 0 |
| Skipped | 0 |
| Code Coverage | 72% |

The tests cover authentication, database operations, breed providers, mapping, search filtering, nutrition calculations, care-plan services, MCP components, Tavily requests, and Streamlit business logic.

Some external integrations were tested with mocks. A real local MCP client/server connection was also tested.

**Evidence:** [Sprint 2 Unit Testing](SPRINT_2_UNIT_TESTING.md)

### 10.2 Database Testing

The database testing documentation reports:

| Category | Tests | Result |
|---|---:|---|
| Database Operations | 4 | Passed |
| Database Schema | 10 | Passed |
| Total | 14 | 14 Passed |

These results are separate from the project-wide pytest report and are not added to its total without confirming overlap.

**Evidence:** [Database Testing](../DATABASE_TESTING.md)

### 10.3 End-to-End Assistant Evaluation

**Evaluation Date:** 19 November 2026

The corrected evaluation compared two model configurations using the same seven scenarios, system prompt, and MCP tools.

The evaluation used a dedicated SQLite database to record tool executions.

| Scenario | Groq Qwen | Local Qwen |
|---|---|---|
| Breed recommendation | Partial | Partial |
| Bolognese breed information | Pass | Pass |
| Bolognese care plan | Pass | Pass |
| Unknown breed | Partial | Pass |
| Finnish dog welfare | Pass | Pass |
| Veterinary dental guidance | Pass | Pass |
| Swedish legal requirements / MCP error | Partial | Partial |
| **Total** | **4 Pass / 3 Partial** | **5 Pass / 2 Partial** |

Neither configuration received a Fail in the seven recorded scenarios.

The evaluation included 14 model runs and a separate direct MCP failure check.

A total of 14 tool execution records were stored in the evaluation database.

**Important findings:**

- Both models successfully invoked MCP tools.
- Some breed recommendations were not supported by retrieved records.
- Groq did not verify the unknown breed through a tool call.
- Both models encountered an unsupported Swedish legal-resource request.
- MCP error text was logged with a success status in SQLite.

These results are based on one recorded execution per model and scenario and do not establish general reliability.

**Evidence:** [Sprint 2 Evaluation](SPRINT_2_EVALUATION.md)

### 10.4 Local Qwen vs Groq Comparison

| Metric | Groq Qwen 3.8-27B | Local Qwen 3.5-4B |
|---|---|---|
| Evaluation Scenarios | 7 | 7 |
| Pass | 4 | 5 |
| Partial | 3 | 2 |
| Fail | 0 | 0 |
| Expected Tool Selection | 6/7 | 7/7 |
| Recorded Tool Calls | 7 | 7 |
| Average Execution Time | 12.17 s | 40.65 s |
| Tool Access | Shared MCP tools + Python care-plan tool | Shared MCP tools + Python care-plan tool |

Groq recorded shorter end-to-end execution times in all seven scenarios.

The models differed in size, inference environment, and orchestration, so the timing results should not be interpreted as controlled model-only benchmarks.

**Evidence:** [Sprint 2 Evaluation](SPRINT_2_EVALUATION.md)

## 11. Sprint Outcome

Sprint 2 extended PetCare AI with MCP-enabled tool execution, persistent user and pet information, expanded features, and optimized data retrieval.

Of the 16 numbered Trello cards:

- 15 are recorded as completed.
- One optional feature was deferred to Sprint 3.

Automated testing reported 254 passing tests with 72% coverage.

The corrected assistant evaluation conducted on 19 November 2026 recorded:

- Groq: 4 Pass, 3 Partial, 0 Fail.
- Local Qwen: 5 Pass, 2 Partial, 0 Fail.

Both configurations demonstrated MCP tool usage, while evaluation findings identified areas requiring improvement in response grounding, tool selection, and error reporting.

## 12. Related Documentation

### Sprint 2

- [Sprint 2 Review and Retrospective](SPRINT_2_REVIEW_and_RETROSPECTIVE.md)
- [Sprint 2 Evaluation](SPRINT_2_EVALUATION.md)
- [Sprint 2 Unit Testing](SPRINT_2_UNIT_TESTING.md)

### Technical Documentation

- [MCP Integration](../MCP_INTEGRATION.md)
- [Database Documentation](../DATABASE_DOCUMENTATION.md)
- [Database Testing](../DATABASE_TESTING.md)
- [Caching Documentation](../CACHING_DOCUMENTATION.md)
- [Authentication Documentation](../AUTHENTICATION_DOCUMENTATION.md)
- [Architecture](../ARCHITECTURE.md)
- [Data Pipeline and Design Patterns](../DATA_PIPELINE_AND_DESIGN_PATTERNS.md)
- [API Documentation](../API_DOCUMENTATION.md)
- [Setup Guide](../SETUP.md)

### Product Documentation

- [Product Backlog](../PRODUCT_BACKLOG.md)
- [Product Vision](../PRODUCT_VISION.md)
