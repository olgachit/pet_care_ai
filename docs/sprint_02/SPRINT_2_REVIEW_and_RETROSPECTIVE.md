
# Sprint 2 Review and Retrospective — PetCare AI

## 1. Sprint Information

| Field | Details |
|---|---|
| Project | PetCare AI |
| Course | Neural Networks — Metropolia University of Applied Sciences |
| Sprint Period | 5–18 November 2026 |
| Sprint Review Date | 18 November 2026 |
| Updated Evaluation Date | 19 November 2026 |
| Scrum Master | Twe He Gam Aung |
| Product Owner | Sandip Ranjit |
| Developers | Twe He Gam Aung, Sandip Ranjit, Dinal Maha Vidanelage, Olga Chitembo |

## 2. Sprint Goal and Outcome

### Sprint Goal

Extend the PetCare AI prototype with MCP integration, new user and pet management features, improved data retrieval, and automated testing while preserving Sprint 1 functionality.

### Sprint Outcome

The team completed the selected core Sprint 2 implementation work.

The increment includes:

- An MCP server and client integrated with the AI assistant.
- User authentication and persistent pet profiles.
- Compatibility search and nutrition functionality.
- Streamlit interface enhancements.
- Caching and background breed-data preloading.
- Persistent conversations and tool execution history.
- Automated testing and end-to-end assistant evaluation.
- Updated project and Scrum documentation.

**Backlog outcome:** 15 completed cards and one optional feature deferred to Sprint 3.

## 3. Sprint 1 Baseline and Sprint 2 Increment

| Area | Sprint 1 Foundation | Sprint 2 Increment |
|---|---|---|
| AI Assistant | Qwen with LangChain tools | MCP-enabled assistant workflow |
| External Data | Dog API and The Cat API | Existing APIs with optimized retrieval |
| Pet Features | Breed search and care guidance | Compatibility search, nutrition, and profiles |
| Database | Initial application persistence | Expanded SQLite database |
| Interface | Initial Streamlit application | Updated interface with additional functionality |
| Testing | Initial functional and model evaluation | Automated tests and end-to-end evaluation |
| Architecture | Existing tools and services | Integrated MCP client/server architecture |

The Sprint 2 implementation extends the same application rather than creating a separate product.

## 4. Sprint Backlog Results

| Card | Trello Card Title | Outcome |
|---|---|---|
| #1 | User Profile / Authentication | Completed |
| #2 | Create pet profile | Completed |
| #3 | Implement pet compatibility search tool | Completed |
| #4 | Integrate external MCP server | Completed |
| #5 | Nutrition Calculator | Completed |
| #6 | Image Classification(optional) | Deferred to Sprint 3 |
| #7 | End to End Testing | Completed |
| #8 | Implement MCP for PetCare AI | Completed |
| #9 | UI update | Completed |
| #10 | Implement Caching Proxy for Breed Data | Completed |
| #11 | Implement Background Preloading for Breed Data | Completed |
| #12 | Store and Manage Conversation History | Completed |
| #13 | Implement Unit Tests for Sprint 2 Features | Completed |
| #14 | Compare Qwen Models (Local Model vs Groq) | Completed |
| #15 | Conduct Sprint Review and Retrospective | Completed |
| #16 | Update Sprint 2 Documentation | Completed |

**Summary:** 15 completed and one optional feature deferred.

## 5. Working Product Increment

### 5.1 MCP Integration

PetCare AI uses a project-owned MCP server and a client based on LangChain's `MCPAdapter`.

The server uses the Python MCP SDK and local `stdio` communication.

The MCP server exposes:

| MCP Tool | Functionality |
|---|---|
| `search_pets_mcp` | Search dog and cat breeds |
| `get_breed_info_mcp` | Retrieve detailed breed information |
| `search_pet_care_resources_mcp` | Retrieve approved pet-care resources |

The regular Python `create_care_plan_tool` remains available alongside the MCP tools.

**Application workflow:**

Streamlit → AI Agent → MCP Client → MCP Server → Application Services → Tool Results → Assistant Response

The corrected evaluation confirmed that both local Qwen and Groq-hosted Qwen used the same MCP adapter and server.

Both models were provided with an identical system prompt and tool registry containing three MCP tools and one Python care-plan tool.

The local model was adapted to execute MCP calls instead of using direct Python substitutes for those operations.

**Evidence:** [MCP Integration](../MCP_INTEGRATION.md), [Sprint 2 Evaluation](SPRINT_2_EVALUATION.md)

### 5.2 Database and User Management

SQLite supports:

- Registered users and authentication sessions.
- Pet profiles and recommendation preferences.
- Conversations and messages.
- AI tool execution records.

The database includes seven main tables, foreign-key constraints, ownership checks, and schema migration support.

**Evidence:**
- [Database Documentation](../DATABASE_DOCUMENTATION.md)
- [Database Testing](../DATABASE_TESTING.md)

### 5.3 Additional Features and Optimization

The sprint extended the application with:

- Pet compatibility search.
- Nutrition calculations.
- User and pet profile management.
- Conversation history.
- Streamlit improvements.
- Breed-data caching and background preloading.

These features build on the existing provider, mapper, and service architecture.

**Evidence:** [Caching Documentation](../CACHING_DOCUMENTATION.md), [Unit Testing](SPRINT_2_UNIT_TESTING.md)

## 6. Sprint Review Demonstration and Evidence

The Sprint Review examines the integrated PetCare AI increment and its continued support for Sprint 1 functionality.

The corrected evaluation provides the following supporting evidence.

| ID | Demonstration / Verification | Observed Evidence | Outcome |
|---|---|---|---|
| D-01 | Breed recommendation | Both models called MCP breed search but included recommendations not fully supported by the returned records | Partial |
| D-02 | Breed information | Both models retrieved Bolognese information through MCP | Pass |
| D-03 | Care-plan generation | Both models used the regular Python care-plan tool | Pass |
| D-04 | Finnish dog welfare | Both models retrieved Finnish Food Authority information through MCP | Pass |
| D-05 | Unknown breed | Local Qwen verified `not_found`; Groq did not call the lookup tool | Mixed |
| D-06 | MCP error handling | Unsupported Swedish legal search returned a generic MCP tool error | Partial |
| D-07 | Database operations | Automated tests verified persistence, relationships, and constraints | Pass |

The model evaluation was updated on 19 November 2026, following the Sprint 2 period.

The documented scenarios provide execution and tool evidence. The corrected report does not independently establish a complete MCP trace for a Streamlit GUI interaction.

**Evidence:** [Sprint 2 Evaluation](SPRINT_2_EVALUATION.md)

## 7. Testing and Evaluation

### 7.1 Automated Unit and Component Testing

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

Testing includes:

- Authentication and registration.
- Database operations and constraints.
- Breed API providers and data mapping.
- Breed search validation and filtering.
- Nutrition and care-plan calculations.
- MCP server/client functionality.
- Tool discovery and execution.
- Tavily request validation.
- Streamlit page and business logic.

Several integration paths use mocks. The test suite also contains a real local MCP client/server connection test.

Unit tests verify individual functions and components but do not replace assistant-level evaluation.

**Evidence:** [Sprint 2 Unit Testing](SPRINT_2_UNIT_TESTING.md)

### 7.2 Database Testing

The database-specific testing report documents:

| Category | Tests | Result |
|---|---:|---|
| Database Operations | 4 | Passed |
| Database Schema | 10 | Passed |
| Total | 14 | 14 Passed |

These results are documented separately from the project-wide pytest run.

**Evidence:** [Database Testing](../DATABASE_TESTING.md)

### 7.3 End-to-End Assistant Evaluation

**Evaluation Date:** 19 November 2026

The corrected evaluation assessed two Qwen configurations using:

- The same seven user requests.
- The same system prompt.
- The same three MCP tools.
- The same Python care-plan tool.
- The same MCP adapter and server.

The evaluation used an isolated SQLite database to record tool execution evidence.

#### Evaluation Scenarios

| Scenario | Groq Qwen | Local Qwen | Main Finding |
|---|---|---|---|
| Breed recommendation | Partial | Partial | Both invoked MCP but included unsupported recommendations |
| Bolognese information | Pass | Pass | Both retrieved the expected breed information |
| Bolognese care plan | Pass | Pass | Both used the Python care-plan tool |
| Unknown breed | Partial | Pass | Groq skipped verification; local Qwen retrieved `not_found` |
| Finnish dog welfare | Pass | Pass | Both used MCP to retrieve official Finnish sources |
| Veterinary dental guidance | Pass | Pass | Both retrieved veterinary reference information |
| Swedish legal requirements | Partial | Partial | MCP returned an error; failure handling was incomplete |

#### Recorded Outcomes

| Metric | Groq Qwen | Local Qwen |
|---|---:|---:|
| Scenarios | 7 | 7 |
| Pass | 4 | 5 |
| Partial | 3 | 2 |
| Fail | 0 | 0 |
| Expected Tool Selection | 6/7 | 7/7 |
| Tool Execution Records | 7 | 7 |

The evaluation recorded 14 model runs and 14 SQLite tool execution records.

The report also includes a direct MCP failure check performed without either language model.

#### Main Findings

- Both configurations successfully used MCP tools.
- Local Qwen selected the expected tool in all seven scenarios.
- Groq skipped the breed lookup in the unknown-breed scenario.
- Both models sometimes generated recommendations or additional claims not supported by retrieved records.
- The unsupported Swedish legal request produced a generic MCP error.
- The SQLite logs recorded the MCP error as a successful execution despite the error returned by the tool.

The evaluation results are manual judgments based on recorded behavior and supporting evidence.

One execution per model and scenario does not establish general reliability or repeatability.

**Evidence:** [Sprint 2 Evaluation](SPRINT_2_EVALUATION.md)

### 7.4 Local Qwen vs Groq Comparison

| Configuration | Model | Execution |
|---|---|---|
| Groq | `qwen/qwen3.8-27b` | Hosted Groq inference with MCP tools |
| Local | `Qwen/Qwen3.5-4B` | Google Colab, 4-bit quantization, MCP tools |

Both models used the same three MCP tools and Python care-plan tool.

#### Comparison Results

| Metric | Groq Qwen | Local Qwen |
|---|---:|---:|
| Pass | 4 | 5 |
| Partial | 3 | 2 |
| Fail | 0 | 0 |
| Expected Tool Selection | 6/7 | 7/7 |
| Average Execution Time | 12.17 s | 40.65 s |

Groq was faster in all seven recorded executions.

Local Qwen achieved one additional Pass and demonstrated the expected tool verification in the unknown-breed scenario.

The models differed in size, inference environment, and orchestration. These timings include application and tool overhead and should not be treated as controlled model-only benchmarks.

**Evidence:** [Sprint 2 Evaluation](SPRINT_2_EVALUATION.md)

## 8. Scrum Process and Team Collaboration

### 8.1 Sprint Planning

The team selected Sprint 2 tasks based on course requirements, the existing Sprint 1 implementation, product priorities, and technical dependencies.

Trello was used to organize tasks and assign responsibilities.

### 8.2 Communication

The team used Zoom and WhatsApp for coordination.

Zoom meetings were held on:

- 6 November 2026
- 8 November 2026
- 10 November 2026
- 14 November 2026
- 17 November 2026
- 18 November 2026

Daily communication took place through WhatsApp, with additional project discussions during course sessions.

### 8.3 Team Responsibilities

The Scrum Master coordinated sprint activities, monitored progress, and prepared Scrum documentation.

The Product Owner supported product prioritization and scope decisions.

All four members participated in development, integration, testing, and preparation for the review.

## 9. Challenges and Scope Adaptation

### 9.1 Growing Project Complexity

As the application expanded, development required more coordination across services, data handling, MCP integration, and application features.

The team addressed these challenges through communication and integration work.

### 9.2 MCP Integration

The MCP implementation required asynchronous tool execution within the existing AI agent workflow.

The team integrated MCP through the existing agent architecture while retaining the Streamlit application interface.

### 9.3 Reduced Development Capacity

The Scrum Master's illness reduced available development time during Sprint 2.

The team prioritized mandatory requirements and deferred the optional image classification feature.

| Card | Feature | Outcome | Next Action |
|---|---|---|---|
| #6 | Image Classification(optional) | Deferred | Reconsider during Sprint 3 Planning |

The card was moved to the Trello Blockers/limitations list.

## 10. Review Findings and Product Backlog Updates

The evaluation identified improvement areas affecting product quality and reliability.

| Finding | Product Backlog Action |
|---|---|
| Unsupported breed recommendations | Strengthen response grounding against retrieved records |
| Missing breed verification in Groq | Improve tool-selection and lookup behavior |
| Generic MCP error messages | Improve error propagation and diagnostics |
| Incorrect success logging for tool errors | Distinguish application errors from successful execution |
| Limited evaluation repetitions | Expand repeated end-to-end testing |
| Deferred optional image classification | Reconsider during Sprint 3 Planning |

Formal stakeholder feedback and review acceptance decisions are not recorded in the supplied evidence.

## 11. Sprint Retrospective

### 11.1 What Went Well

The team completed the selected core implementation work while extending an increasingly complex AI application.

Regular Zoom meetings and WhatsApp communication supported task coordination.

The implementation of MCP and expanded automated testing provided a stronger foundation for future development.

The team also adapted sprint scope to account for reduced capacity.

### 11.2 What Could Be Improved

The growing codebase increased the need for coordination between components.

MCP integration and data-pipeline changes required additional technical preparation.

The corrected evaluation highlighted areas requiring improvement in tool selection, response grounding, and error reporting.

The team also recognized the importance of separating optional work from mandatory sprint commitments.

### 11.3 Improvement Actions

| Improvement | Responsible Members | Expected Benefit |
|---|---|---|
| Coordinate changes to shared components earlier | All developers | Reduce integration difficulties |
| Identify technical dependencies during Sprint Planning | Scrum Master and developers | Improve planning |
| Test new features incrementally | All developers | Detect issues earlier |
| Validate AI answers against tool results | AI contributors | Improve answer reliability |
| Improve MCP error handling and logging | MCP contributors | Make failures easier to diagnose |
| Separate mandatory and optional tasks | Scrum Master and Product Owner | Improve capacity planning |

### Retrospective Conclusion

Sprint 2 demonstrated the team's ability to extend an existing AI application through collaboration, MCP integration, and automated testing.

The experience highlighted the importance of clear architecture, team coordination, incremental testing, and accurate evaluation evidence.

These lessons will guide future development.

## 12. Sprint 3 Recommendations

| Priority Area | Proposed Improvement |
|---|---|
| Image Classification | Reconsider the deferred optional feature |
| Retrieval-Augmented Generation (RAG) | Explore knowledge retrieval to improve response grounding |
| Model Fine-Tuning | Investigate domain-specific model improvements |
| Response Accuracy | Verify generated claims against tool results |
| MCP Reliability | Improve tool selection, error reporting, and execution logging |
| Testing | Expand repeatable end-to-end and regression testing |
| Performance | Continue optimizing data retrieval and responsiveness |

RAG and model fine-tuning are proposed future work, not completed Sprint 2 features.

## 13. Sprint Review Conclusion

Sprint 2 extended PetCare AI with MCP integration, persistent user and pet data, expanded application features, and improved data handling.

The team recorded 15 completed backlog cards and deferred one optional feature to Sprint 3.

Automated testing reported:

- 254 passing tests.
- 24 additional subtests.
- Zero failures.
- 72% code coverage.

The corrected model evaluation recorded:

| Model | Pass | Partial | Fail |
|---|---:|---:|---:|
| Groq Qwen | 4 | 3 | 0 |
| Local Qwen | 5 | 2 | 0 |

Both models demonstrated MCP tool execution under the tested conditions.

Local Qwen achieved one additional Pass, while Groq recorded shorter execution times in all seven scenarios.

The evaluation identified limitations in response grounding, tool verification, and error handling.

These findings provide specific priorities for improving the application in future sprints.

## 14. Supporting Documentation

### Sprint 2 Artifacts

- [Sprint 2 Backlog](SPRINT_2_BACKLOG.md)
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
