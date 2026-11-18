
# Sprint 2 Review and Retrospective — PetCare AI

## 1. Sprint Information

| Field | Details |
|---|---|
| Project | PetCare AI |
| Course | Neural Networks — Metropolia University of Applied Sciences |
| Sprint | Sprint 2 |
| Sprint Period | 5–18 November 2026 |
| Sprint Review Date | 18 November 2026 |
| Scrum Master | Twe He Gam Aung |
| Product Owner | Sandip Ranjit |
| Developers | Twe He Gam Aung, Sandip Ranjit, Dinal Maha Vidanelage, Olga Chitembo |

## 2. Sprint Goal and Outcome

### Sprint Goal

Extend the existing PetCare AI prototype with MCP integration, additional user and pet management features, improved data retrieval performance, and stronger testing while preserving the core functionality developed during Sprint 1.

### Sprint Goal Outcome

The team completed the selected core Sprint 2 implementation work and expanded the application into a more integrated AI-powered pet-care assistant.

The increment includes:

- An MCP server and client integrated with the Groq AI agent.
- User authentication and persistent pet profiles.
- Compatibility search and nutrition functionality.
- An updated Streamlit interface.
- Breed-data caching and background preloading.
- Persistent conversations and tool execution history.
- Automated testing and end-to-end assistant evaluation.
- Updated architecture and Scrum documentation.

**Backlog outcome:** 15 of 16 numbered cards completed. One optional feature, image classification, was deferred to Sprint 3 due to reduced development capacity.

The scope adjustment did not affect the core Sprint Goal.

## 3. Sprint 1 Baseline and Sprint 2 Increment

Sprint 2 continued development of the same PetCare AI application rather than creating a separate MCP demonstration.

| Area | Sprint 1 Foundation | Sprint 2 Increment |
|---|---|---|
| AI Assistant | Qwen assistant with LangChain tools | MCP-enabled Groq agent |
| Breed Information | Dog API and The Cat API | Expanded search and optimized data retrieval |
| Pet Features | Breed recommendations and basic care guidance | Compatibility search, nutrition calculator, and pet profiles |
| User Management | Basic conversation context | Authentication and persistent user profiles |
| Database | Initial application persistence | Expanded SQLite database with seven tables |
| Interface | Initial Streamlit application | Updated interface with additional functionality |
| Testing | Initial functional and model evaluation | Automated tests and end-to-end assistant evaluation |
| Architecture | Existing tools and services | Integrated MCP client/server workflow |

The Sprint 2 implementation preserves the original product direction while expanding its capabilities.

## 4. Sprint Backlog Results

The completed work is recorded using the original Trello card numbers and updated titles.

| Card | Trello Card Title | Sprint 2 Outcome |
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

### Sprint Completion Summary

| Status | Cards |
|---|---:|
| Completed | 15 |
| Deferred | 1 |
| Total | 16 |

Image classification was excluded from the delivered Sprint 2 increment and moved to the Sprint 3 backlog for reconsideration.

## 5. Working Product Increment

### 5.1 MCP Client and Server Integration

A major Sprint 2 improvement was the implementation of the Model Context Protocol (MCP).

PetCare AI uses a project-owned MCP server and an MCP client connected to the Groq agent.

The architecture includes:

- Python MCP SDK.
- LangChain `MCPAdapter`.
- Local `stdio` transport.
- Asynchronous MCP tool execution.
- The existing Groq agent and Streamlit interface.

The MCP server exposes three tools:

| MCP Tool | Functionality |
|---|---|
| `search_pets_mcp` | Searches dog and cat breeds |
| `get_breed_info_mcp` | Retrieves detailed breed information |
| `search_pet_care_resources_mcp` | Searches approved external pet-care resources |

The `create_care_plan_tool` remains a local LangChain tool.

The MCP client starts the local server automatically, discovers available tools, and makes them accessible to the Groq agent.

**Integrated workflow:**

Streamlit → Groq Agent → MCP Client → MCP Server → Application Services / External Resources → Tool Result → Assistant Response

External resource search uses Tavily as a search provider through the MCP-exposed resource tool.

**Evidence:** [MCP Integration Documentation](../MCP_INTEGRATION.md)

### 5.2 Database and User Management

The SQLite database supports seven principal entities:

1. `users`
2. `auth_sessions`
3. `pets`
4. `recommendation_profiles`
5. `conversations`
6. `messages`
7. `tool_execution_logs`

The database supports:

- User registration and authentication.
- Persistent login sessions.
- Saved pet profiles.
- Recommendation preferences.
- Guest and registered-user conversations.
- Stored messages and tool execution history.
- Data integrity and ownership checks.

The implementation includes foreign-key constraints, cascading deletes, indexes, and schema migrations.

**Evidence:**
- [Database Documentation](../DATABASE_DOCUMENTATION.md)
- [Database Testing](../DATABASE_TESTING.md)

### 5.3 Data Pipeline and Performance

The breed-data pipeline was extended with caching and background preloading.

These improvements support more efficient retrieval of breed information while preserving the existing providers, mappers, and services.

**Evidence:** [Caching Documentation](../CACHING_DOCUMENTATION.md)

### 5.4 Additional Application Features

Sprint 2 also extended the application with:

- User authentication.
- Pet profile creation and management.
- Compatibility-based breed search.
- Nutrition and portion calculations.
- Streamlit UI enhancements.
- Conversation history management.

These features extend the original pet-care assistant into a more complete application.

## 6. Sprint Review Demonstration

The Sprint Review examines the working Sprint 2 increment, including preserved Sprint 1 functionality, additional application features, and MCP-enabled interactions.

### Demonstration and Verification Evidence

| ID | Demonstration / Verification | Evidence | Outcome |
|---|---|---|---|
| D-01 | Existing breed recommendation workflow | Groq evaluation R1: MCP breed search executed, with an unsupported additional recommendation identified | Pass with limitation |
| D-02 | Breed information retrieval | Groq evaluation R2: Bolognese details matched retrieved breed data | Pass |
| D-03 | Care-plan generation | Groq evaluation R3: Existing care-plan tool returned a structured checklist | Pass |
| D-04 | MCP resource search | Groq evaluation R5: Finnish Food Authority results retrieved through MCP | Pass |
| D-05 | MCP error handling | Groq evaluation R7: Sweden-specific legal search returned an error with incomplete handling | Partial |
| D-06 | Streamlit interaction | Recorded GUI observation displayed an answer with Finnish Food Authority links | Pass |
| D-07 | Database operations | Automated tests verified persistence, ownership, constraints, and data integrity | Pass |

The automated and recorded evaluation evidence supports these outcomes. The Streamlit screenshot confirms visible user-facing behavior but does not independently verify the internal MCP trace for that particular GUI request.

**Supporting evidence:**
- [Sprint 2 Evaluation](SPRINT_2_EVALUATION.md)
- [Sprint 2 Unit Testing](SPRINT_2_UNIT_TESTING.md)

## 7. Testing and Evaluation

### 7.1 Automated Unit and Component Testing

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

The automated tests cover:

- Authentication, registration, and session handling.
- SQLite database operations and constraints.
- Breed API providers, mapping, and search validation.
- Care-plan services and nutrition calculations.
- MCP server metadata, tool discovery, and client connection.
- MCP integration and error scenarios using mocks.
- Tavily request validation and provider errors.
- Streamlit page and business-logic behavior.

The test suite includes a real local MCP client/server connection test, while several external service interactions are tested using mocks.

These tests verify application components but do not replace complete assistant evaluation.

The reported coverage is 72% rather than complete coverage.

**Full report:** [Sprint 2 Unit Testing](SPRINT_2_UNIT_TESTING.md)

### 7.2 Database Testing

The database-specific test report documents 14 passing tests:

| Category | Tests | Result |
|---|---:|---|
| Database Operations | 4 | Passed |
| Database Schema | 10 | Passed |
| Total | 14 | 14 Passed |

The tests verify database persistence, constraints, relationships, and integrity.

These results are presented separately from the larger pytest report.

**Full report:** [Database Testing](../DATABASE_TESTING.md)

### 7.3 End-to-End Assistant Evaluation

The assistant evaluation was conducted on 18 November 2026.

It examined complete request-to-answer behavior using seven scenarios covering Sprint 1 functionality, MCP-enabled retrieval, error handling, and care-plan generation.

An additional Streamlit GUI interaction was recorded.

#### Groq Assistant Evaluation

| ID | Scenario | Actual Result | Outcome |
|---|---|---|---|
| E-01 | Breed recommendation | MCP breed search succeeded, but one recommendation was not supported by the returned records | Pass |
| E-02 | Breed information | Retrieved Bolognese details matched the source record; an additional claim was not verified | Pass |
| E-03 | Unknown breed | Avoided inventing details but did not call the expected breed lookup tool | Partial |
| E-04 | Finnish dog welfare | MCP resource search returned official Finnish Food Authority information | Pass |
| E-05 | Sweden legal search | MCP tool returned an error; failure reporting was incomplete | Partial |
| E-06 | Care-plan generation | Existing local tool returned the requested care checklist | Pass |
| E-07 | Veterinary dental guidance | MCP resource search returned Merck Veterinary Manual information | Pass |

#### Evaluation Summary

| Metric | Result |
|---|---:|
| Groq Scenarios | 7 |
| Passed | 5 |
| Partially Passed | 2 |
| Failed | 0 |
| Separate Streamlit GUI Observation | Pass |

The recorded Streamlit interaction showed a readable response to a Finnish dog-welfare question, including links to official sources.

The evaluation also included a separate direct MCP failure check, which confirmed that an error response was returned but lacked a useful explanation.

#### Main Findings

- Existing breed search, breed information retrieval, and care-plan functionality were preserved.
- MCP integration successfully supported breed retrieval and approved external resource searches.
- Some AI-generated statements exceeded the available verified tool data.
- The unknown-breed scenario did not always invoke the expected verification tool.
- MCP error responses require clearer information and more accurate execution-status logging.

A repeated Finnish welfare scenario also showed variation between runs: an earlier attempt returned tool-call markup, while the later saved run completed successfully.

The recorded results describe the tested scenarios and do not establish a general reliability rate.

**Full evaluation:** [Sprint 2 Evaluation](SPRINT_2_EVALUATION.md)

### 7.4 Local Qwen vs Groq Comparison

The team compared two Qwen configurations using the same seven questions.

| Configuration | Model | Execution |
|---|---|---|
| Groq | `qwen/qwen3.8-27b` | Hosted through Groq, using MCP tools |
| Local | `Qwen/Qwen3.5-4B` | Google Colab with 4-bit quantization, using direct Python tools |

#### Comparison Results

| Metric | Groq Qwen | Local Qwen |
|---|---:|---:|
| Scenarios | 7 | 7 |
| Pass | 5 | 6 |
| Partial | 2 | 1 |
| Fail | 0 | 0 |
| Recorded Response Time | Faster in all seven runs | Slower in all seven runs |

Both configurations successfully performed breed information retrieval, care-plan generation, and supported resource searches.

Local Qwen performed the expected breed lookup for the nonexistent breed, while Groq answered without making that tool call.

Both configurations encountered limitations in the unsupported Sweden-specific legal search.

The Groq configuration was faster in all seven recorded runs. However, the models used different execution paths, so the timing results include differences in tools and application overhead.

Neither configuration consistently restricted every generated statement to verified source information.

**Full comparison:** [Sprint 2 Evaluation](SPRINT_2_EVALUATION.md)

## 8. Scrum Process and Team Collaboration

### 8.1 Sprint Planning

Sprint 2 tasks were selected based on the existing Sprint 1 product, the course requirements, product value, and technical dependencies.

The team organized the tasks in Trello and assigned development responsibilities.

### 8.2 Team Communication

The team used Zoom and WhatsApp to communicate throughout the sprint.

Recorded Zoom meetings were held on:

- 6 November 2026
- 8 November 2026
- 10 November 2026
- 14 November 2026
- 17 November 2026
- 18 November 2026

Daily coordination also took place through WhatsApp, with additional project discussions during course sessions.

### 8.3 Development Coordination

The Scrum Master coordinated sprint activities, tracked progress, supported issue resolution, and prepared Scrum documentation.

The Product Owner managed product priorities and supported scope decisions.

All four members contributed to development, integration, testing, and review preparation.

Trello was used to maintain visibility of completed, ongoing, and deferred work.

## 9. Challenges and Scope Adaptation

### 9.1 Growing Application Complexity

As the project expanded, integrating additional features into the existing codebase required more coordination.

The breed-data pipeline, database functionality, and MCP architecture introduced dependencies between application components.

The team managed these challenges through communication and incremental integration.

### 9.2 MCP Integration

Introducing MCP required the existing Groq agent to support asynchronous MCP tool execution while maintaining compatibility with the Streamlit interface.

The implemented solution uses an asynchronous MCP session internally and a synchronous wrapper for the Streamlit-facing agent function.

### 9.3 Reduced Development Capacity

The Scrum Master's illness reduced available development time during Sprint 2.

The team prioritized the required sprint functionality and deferred the optional image classification feature.

| Card | Feature | Sprint 2 Outcome | Next Action |
|---|---|---|---|
| #6 | Image Classification(optional) | Deferred | Reconsider during Sprint 3 Planning |

The card was moved to Trello's **Blockers/limitations** list.

This scope adjustment allowed the team to focus on the core Sprint Goal.

## 10. Sprint Review Feedback and Product Backlog Updates

### Review Feedback

The Sprint Review was scheduled for 18 November 2026. Formal stakeholder feedback and final review acceptance decisions are not recorded in the available sprint evidence.

### Product Backlog Updates

| Backlog Area | Decision | Next Action |
|---|---|---|
| Image Classification(optional) | Deferred from Sprint 2 | Reassess during Sprint 3 Planning |
| AI Response Grounding | Improve alignment between generated answers and verified tool results | Add stricter source verification |
| MCP Error Handling | Improve diagnostic information and error-status reporting | Refine error propagation and logging |
| Assistant Evaluation | Expand testing beyond the selected scenarios | Add repeatable regression and integration evaluations |

The Product Backlog continues to reflect future development priorities based on implementation experience and evaluation findings.

## 11. Sprint Retrospective

### 11.1 What Went Well

The team completed the selected core implementation work despite increasing technical complexity.

Regular Zoom meetings and WhatsApp communication supported task coordination and integration.

The team successfully extended the existing architecture with MCP, additional application features, and automated testing.

The automated test suite provided broader verification of application components.

### 11.2 What Could Be Improved

The expanding codebase increased the need for coordination when changing shared components.

Data-pipeline optimization and MCP integration required additional technical preparation.

Assistant evaluation also revealed limitations in response grounding, tool verification, and error handling.

Reduced development availability highlighted the importance of planning optional work according to team capacity.

### 11.3 Improvement Actions

| Improvement | Responsible Members | Expected Benefit |
|---|---|---|
| Coordinate changes to shared components earlier | All developers | Reduce integration difficulties |
| Identify technical dependencies during Sprint Planning | Scrum Master and developers | Improve task planning |
| Run relevant tests during feature development | All developers | Detect problems earlier |
| Improve source verification and MCP error handling | AI and MCP contributors | Increase response reliability |
| Separate mandatory and optional sprint work | Scrum Master and Product Owner | Improve capacity planning |
| Update documentation alongside implementation | Responsible developers | Maintain accurate technical documentation |

### Retrospective Conclusion

Sprint 2 demonstrated the team's ability to extend a growing AI application while coordinating work across multiple components.

The experience highlighted the importance of clear architecture, incremental testing, team communication, and realistic sprint planning.

These lessons will guide future development and improvements.

## 12. Sprint 3 Recommendations

Based on the Sprint 2 outcomes, the team identified the following future priorities:

| Priority Area | Planned Improvement |
|---|---|
| Image Classification | Reconsider the deferred optional feature |
| Retrieval-Augmented Generation (RAG) | Explore knowledge retrieval for more grounded responses |
| Model Fine-Tuning | Investigate domain-specific improvements for pet-care tasks |
| AI Reliability | Improve response grounding and source verification |
| Error Handling | Improve MCP and external-service failure reporting |
| Testing | Expand automated integration and end-to-end regression testing |
| Performance | Continue optimizing data retrieval and application responsiveness |

RAG and fine-tuning are proposed future development activities and were not part of the completed Sprint 2 increment.

## 13. Sprint Review Conclusion

Sprint 2 extended PetCare AI from its initial prototype into a more integrated application with MCP-enabled tool execution, persistent user and pet data, expanded functionality, and improved data retrieval.

The team recorded 15 completed backlog cards and deferred one optional feature to Sprint 3.

Automated testing reported **254 passing tests, 24 additional subtests, zero failures, and 72% code coverage**.

End-to-end assistant evaluation recorded **5 Pass and 2 Partial** results for Groq and **6 Pass and 1 Partial** for local Qwen across seven scenarios each.

The results demonstrated functioning breed retrieval, care-plan generation, and MCP-backed resource searches while identifying limitations in response grounding, tool verification, and error handling.

The sprint established a foundation for further development, including RAG, model fine-tuning, expanded testing, and additional pet-care functionality.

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
