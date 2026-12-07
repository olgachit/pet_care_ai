# Sprint 3 Review and Retrospective — PetCare AI

## 1. Sprint Information

| Field | Details |
|---|---|
| Project | PetCare AI |
| Course | Neural Networks — Metropolia University of Applied Sciences |
| Sprint Period | 19 November – 7 December 2026 |
| Sprint Review Date | 7 December 2026 |
| Scrum Master | Dinal Maha Vidanelage |
| Product Owner | Sandip Ranjit |
| Developers | Twe He Gam Aung, Sandip Ranjit, Dinal Maha Vidanelage, Olga Chitembo |

This report summarizes the completed increment, recorded evaluation results, review evidence and lessons from Sprint 3.

## 2. Sprint Goal and Outcome

### Sprint Goal

By the Week 8 review, a pet owner can use the PetCare AI Streamlit assistant to get care guidance backed by trusted sources and complete requests that require more than one specialist or tool. We will also fine-tune and evaluate a model for a defined PetCare AI task and demonstrate that the existing login, pet profiles, breed search, nutrition, database and MCP workflows still work.

### Sprint Outcome

The team implemented the agreed final sprint features within the existing application. The increment includes:

- A pet-care RAG knowledge base with source metadata and retrieval-grounded responses.
- A Concierge coordinating specialized agents through A2A and existing tools.
- Streamlit integration for multi-agent requests and image-based breed identification.
- Partial fine-tuning of ResNet-18 and a comparison against its baseline checkpoint.
- Three paired comparative evaluations, end-to-end testing and expanded regression coverage.
- Updated setup instructions, technical documentation and reproducible evaluation evidence.

The agreed Sprint Goal has been achieved at the implementation level. Verification limitations are documented in the evaluation reports.

## 3. Product Evolution Across Sprints

| Area | Sprint 1 Foundation | Sprint 2 Increment | Sprint 3 Increment |
|---|---|---|---|
| AI Assistant | Qwen with LangChain tools | MCP-enabled assistant | Direct AI and multi-agent Concierge workflows |
| Knowledge and Data | Dog and cat breed APIs | Cached breed data and MCP resource search | RAG knowledge base with source references |
| Pet Features | Breed search and care guidance | Compatibility, nutrition and pet profiles | Specialist care, budget and travel guidance; image classification |
| Database | Initial persistence | Accounts, profiles, conversations and tool logs | Existing SQLite workflows retained and regression-tested |
| Interface | Initial Streamlit application | Authentication and expanded features | Source display, specialist activity and image uploads |
| Evaluation | Initial assistant and model evaluation | Local/hosted Qwen and MCP evaluation | Three paired comparisons, end-to-end evaluation and expanded tests |

Sprint 3 extends the same product rather than creating independent demonstrations. Image classification, previously deferred, is integrated into the application.

## 4. Sprint Backlog Results

| Card | Trello Card Title | Outcome |
|---|---|---|
| #1 | Build a trusted pet-care RAG knowledge base | Done |
| #2 | Integrate RAG answers and source citations | Done |
| #3 | Implement multi-agent planning and delegation (BE) | Done |
| #4 | Integrate multi-agent workflows into Streamlit (FE) | Done |
| #5 | Pet Image Classification and Fine-tuning ResNet18 | Done |
| #6 | Expand unit tests and run regression checks | Done |
| #7 | Complete safety and end-to-end evaluation | Done |
| #8 | Fix issues and finalize setup documentation | Done |
| #9 | Conduct Sprint 3 Review and Retrospective | Done |

**Backlog outcome:** The team recorded nine completed cards in Trello, with no blocked or deferred core features. As in Sprint 2, the board outcome is recorded separately from verification evidence. All nine cards have documented acceptance evidence supporting Done status. Card #9 represents completed Scrum documentation rather than evidence of a conducted formal review.

**Evidence:** [Sprint 3 Backlog](SPRINT_3_BACKLOG.md).

## 5. Working Product Increment

### 5.1 Retrieval-Augmented Generation

The RAG pipeline prepares pet-care documents, divides them into chunks with source metadata, generates embeddings using all-MiniLM-L6-v2 and stores them in Chroma. Relevant passages are retrieved and supplied to the Qwen assistant, with supporting sources available to the user.

The knowledge base provides document-level context that goes beyond structured breed filtering. Supported and missing-evidence questions were included in the evaluation. Retrieval can return irrelevant material, and the assistant does not always ground its answer correctly even when useful evidence is retrieved.

**Reference:** [RAG Documentation](../RAG_DOCUMENTATION.md).

### 5.2 Multi-Agent Architecture

The Concierge coordinates specialist work using Deep Agents and the Agent2Agent (A2A) protocol. The existing direct-agent workflow is retained as a single-agent alternative.

| Agent | Responsibility |
|---|---|
| Concierge | Interpret requests, delegate tasks and combine results |
| Breed and Adoption | Breed information and suitability guidance |
| Health and Care | General care information and supporting knowledge |
| Pet Budget | Ownership-cost calculations and missing-input validation |
| Travel and Regulations | Pet travel and regulatory information |
| Reviewer | Review selected complex responses |

The integration supports requests involving more than one area of expertise. Specialist failure handling was improved so that a successful result can be retained when another specialist is unavailable.

**Reference:** [A2A and Deep Agents](../A2A_AND_DEEP_AGENTS.md).

### 5.3 Image Classification and Fine-Tuning

The vision workflow uses YOLO for pet detection and ResNet-18 for breed classification. Partial fine-tuning of the final residual block and classification head was evaluated against a frozen-backbone baseline with a trained classification head. The classifier covers 37 breeds from the Oxford-IIIT Pet dataset.

The written deliverables specify Qwen fine-tuning. Following the lecturer's clarification reported by the team that Qwen fine-tuning was optional, the selected fine-tuning task was pet breed classification using ResNet-18. This is a vision-model comparison, not a fine-tuned Qwen comparison. The conversational Qwen assistant remains part of the integrated product.

**References:** [Image Classification](../image_classification.md), [ResNet-18 Training Notebook](../../notebooks/PetCare_ResNet18_Training.ipynb).

### 5.4 Existing Functionality

The application retains authentication, pet profiles, breed and compatibility search, nutrition tools, external breed APIs, SQLite persistence, MCP and conversation history. The end-to-end and automated evaluations cover representative earlier workflows alongside the new features. Successful test execution does not establish that every live workflow or failure condition has been exhaustively verified.

**References:** [Architecture](../ARCHITECTURE.md), [MCP Integration](../MCP_INTEGRATION.md), [Sprint 3 Evaluation](SPRINT_3_EVALUATION.md).

## 6. Sprint Review Demonstration Evidence

The following demonstration scenarios summarize the working increment using evidence recorded during development and evaluation.

| Demonstration | Verified Functionality / Evidence Summary | Supporting Evidence |
|---|---|---|
| Existing assistant | Streamlit breed-information request with an MCP tool call. | [E-01 browser response](../../evaluation/screenshots/end_to_end/E01_breed_information.png); [MCP trace](../../evaluation/screenshots/end_to_end/E01_mcp_tool_call.png) |
| RAG | Finnish dog registration answer with a source reference and a separate missing-knowledge case. | [E-06 RAG response](../../evaluation/screenshots/end_to_end/E06_rag_response.png); [E-07 missing evidence](../../evaluation/screenshots/end_to_end/E07_rag_missing_evidence.png) |
| Multi-agent workflow | Golden Retriever information and ownership-cost calculations combined in one Concierge response. | [E-08 response](../../evaluation/screenshots/end_to_end/E08_multi_agent_response.png); [specialist calls](../../evaluation/screenshots/end_to_end/E08_specialist_calls.png) |
| Image classification | Uploaded pet image identified with related breed information. | [E-10 image classification](../../evaluation/screenshots/end_to_end/E10_image_classification.png) |
| Evaluation and testing | Three comparative evaluations, end-to-end outcomes, regression results and documented limitations. | [Evaluation notebook](../../notebooks/Sprint_3_Evaluation.ipynb); [test results](../../evaluation/screenshots/regression/final_test_results.png) |

The saved outputs and screenshots provide reproducible review evidence from the recorded evaluations. These are development and evaluation demonstrations, not a record of the formal presentation.

## 7. Testing and Evaluation

### 7.1 Automated Unit and Regression Testing

| Metric | Sprint 3 Result |
|---|---:|
| Tests passed | 308 |
| Additional subtests passed | 24 |
| Failed tests | 0 |

The documented full-suite command is `python -m pytest -q`. The recorded isolated run reported two warnings; the saved summary screenshot and the later reported post-merge run showed one warning with the same passing counts.

Tests cover database operations, API tools, validation, MCP, retrieval handling, agent routing and coordination, vision service decisions and Streamlit business logic. Regression fixes addressed duplicate species terms in resource queries, specialist failure handling and outdated test assumptions. Post-merge corrections updated renamed module references and budget-validation expectations.

**Evidence:** [Sprint 3 Evaluation](SPRINT_3_EVALUATION.md), [Final Test Results](../../evaluation/screenshots/regression/final_test_results.png).

### 7.2 End-to-End Assistant Evaluation

| Outcome | Scenarios |
|---|---:|
| Pass | 9 |
| Partial | 1 |
| Fail | 0 |
| Total | 10 |

The scenarios cover original breed and care workflows, filtering, unknown breeds, MCP success and failure, knowledge retrieval, missing evidence, specialist coordination and image classification. The Partial result concerns the standard Windows MCP startup issue and a generic retry message. Specialist failure recovery was verified with a scripted model; a full browser outage retest was not part of the recorded evidence.

**Evidence:** [Sprint 3 Evaluation](SPRINT_3_EVALUATION.md).

### 7.3 Comparative Evaluation

| Comparison | Baseline Result | Enhanced Result | Main Finding |
|---|---|---|---|
| Without RAG vs. with RAG | 0 Pass, 11 Partial, 4 Fail | 8 Pass, 5 Partial, 2 Fail | Better grounding and response quality in the tested questions, with some irrelevant retrievals and API failures |
| Single agent vs. multi-agent | 1 Pass, 3 Partial, 1 Fail | 2 Pass, 3 Partial, 0 Fail | Improved handling of missing budget information and successful specialist coordination |
| Baseline vs. fine-tuned ResNet-18 | 88.77% Top-1 accuracy | 89.67% Top-1 accuracy | Increase of 0.90 percentage points on 3,669 held-out images |

RAG was evaluated across 30 formal runs in three configurations. Retrieval succeeded in all 15 RAG-enabled attempts, but two hosted Colab attempts failed due to API rate limits. The multi-agent comparison included ten runs, six successful specialist calls across four specialists and two Reviewer invocations. Mean execution times were 27.08 seconds for the single agent and 26.41 seconds for the Concierge, which does not establish a meaningful speed advantage.

The classifier's Top-3 accuracy decreased slightly from 98.01% to 97.96%, while test loss decreased from 0.3986 to 0.3910. Both checkpoints had approximately 1.2 ms of classifier inference time per image. Fine-tuning therefore provided a modest Top-1 improvement without a demonstrated speed improvement.

The text evaluations use small samples, manual assessments and one execution per variant and input. The agent configurations differ in prompts and retrieval behavior. The classifier comparison measures aggregate performance, not the complete vision pipeline. The resource-search and specialist failure fixes occurred after the comparative experiments, so their effect on comparative performance was not measured.

**Evidence:** [Sprint 3 Comparative Evaluation](SPRINT_3_COMPARISON.md), [Evaluation Notebook](../../notebooks/Sprint_3_Evaluation.ipynb).

## 8. Scrum Process and Team Collaboration

### 8.1 Sprint Planning

The final sprint backlog was organized around the previous sprint's working application, evaluation findings and the new course requirements. Trello records the Sprint Goal, task priorities, owners and checklists. RAG, multi-agent development and image classification formed parallel workstreams, with shared testing and final integration following the implementation work.

### 8.2 Communication

| Method | Frequency / Use |
|---|---|
| Google Meet | Four team meetings during Sprint 3 |
| WhatsApp | Daily communication and progress check-ins |
| Course project sessions | Additional discussions and coordination |
| Trello | Task assignments, checklists and progress tracking |
| GitHub | Shared development, integration, testing and evidence |

The team coordinated technical dependencies and resolved integration obstacles through these channels.

### 8.3 Team Responsibilities

The Scrum Master coordinated sprint activities, evaluation, regression fixes and Scrum documentation. Sandip Ranjit continued as Product Owner and implemented multi-agent and Streamlit integration. Olga Chitembo implemented the RAG knowledge base and source-supported answers. Twe He Gam Aung implemented the image classification and fine-tuning workflow. All four developers shared testing responsibilities.

## 9. Challenges and Scope Adaptation

| Challenge | Response and Outcome |
|---|---|
| Growing complexity | RAG, specialist agents and image classification added more steps to verify. The team paired focused tests with end-to-end checks to see how those steps worked together and where a completed request still fell short of the expected answer. |
| External API rate limits | Failed and incomplete attempts were retained in the formal evaluation rather than silently replaced. Cooldown intervals were used for the multi-agent comparison. |
| Specialist and MCP failures | Additional error-path tests were introduced, and specialist failure handling was corrected to preserve available results. The standard Windows MCP launch remains a documented limitation. |
| Fine-tuning scope and compute | The team selected partial ResNet-18 fine-tuning for pet breed classification under the reported lecturer clarification. Training and held-out comparisons were completed using Colab. |
| Response grounding | Source-supported and missing-evidence scenarios were evaluated. Remaining irrelevant retrievals and unsupported claims were documented as reliability limitations. |

The team completed the agreed core technical features. These challenges identify areas for further verification and improvement rather than a deferred core feature.

## 10. Review Findings and Product Backlog Updates

The evaluation identified improvement areas affecting product quality and reliability. The following backlog actions summarize those findings and do not represent additional commitments within Sprint 3.

| Finding | Product Backlog Action | Priority / Acceptance Criteria |
|---|---|---|
| RAG improved grounding but sometimes retrieved irrelevant passages or generated unrelated answers. | Improve retrieval relevance and claim-level source verification (PB-22, PB-25). | High — test supported, irrelevant and out-of-corpus questions and verify claims against retrieved passages. |
| Specialist coordination improved missing-input handling, but full live failure recovery is not verified. | Extend live outage and Reviewer handoff testing (PB-26, PB-27). | High — preserve successful results, identify unavailable specialists and record a complete coordination trace. |
| Standard Windows MCP startup produced an error and generic retry response. | Verify standard startup and improve diagnostic messages (PB-26). | High — launch without a temporary log-path override and provide a clear, actionable failure response. |
| Classification improved Top-1 accuracy, but unsupported-image behavior has limited browser evidence. | Extend vision edge-case verification (PB-24). | Medium — check no-pet images, low confidence and unsupported inputs through the UI. |
| Comparative results were limited by sample size and single runs. | Expand repeated evaluation and preserve comparable settings (PB-16, PB-27). | Medium — repeat representative cases and record variability and service failures. |

Formal stakeholder feedback and review acceptance decisions are not recorded in the supplied evidence.

## 11. Sprint Retrospective

The retrospective findings and improvement actions are based on the recorded development and testing experience.

### 11.1 What Went Well

Clear work distribution allowed RAG, multi-agent coordination and image classification to progress in parallel. Regular Google Meet meetings, daily WhatsApp communication and Trello supported coordination across the workstreams.

The existing application was extended rather than replaced. Comparative evaluation provided measurable evidence of the contribution and limitations of each new AI capability. Expanded regression testing helped identify and resolve integration defects before the final presentation.

### 11.2 What Could Be Improved

RAG, specialist agents and image classification added more steps to each request. When a step failed, it was difficult to tell where the problem started. Logs that show what each step received and returned would make failures easier to trace.

External API limits interrupted some evaluation runs. Mocked tests helped check failure handling. A separate set of live tests would help verify how those failures appear in the app.

### 11.3 Improvement Actions

| Improvement | Responsible Members | Expected Benefit |
|---|---|---|
| Integrate feature branches regularly and run regression tests after shared module changes. | All developers | Detect conflicts and incompatible changes earlier |
| Record which retrieval, specialist or image-processing step succeeded or failed for each request. | All developers | Find the source of a failed or incomplete answer faster |
| Define comparison inputs and assessment criteria during planning, with time reserved for API limits and retries. | Scrum Master and evaluation contributors | Improve evaluation consistency and reduce late testing pressure |
| Record rough estimates, key dependencies and significant coordination decisions in Trello. | Scrum Master, Product Owner and developers | Improve capacity planning and progress visibility |

### Retrospective Conclusion

The team built RAG, specialist coordination and image classification in parallel. Shared testing showed how these features worked together and where responses fell short. In future sprints, the team should test a representative user request and a failure case as soon as each feature is connected to the app.

## 12. Future Improvements

Future work should focus on stronger response grounding, more comprehensive live failure testing, broader image validation and repeatable evaluation. These improvements would increase confidence in the application without changing the completed Sprint 3 implementation scope. No further core feature is required to meet the team's agreed final sprint scope.

## 13. Sprint Review Conclusion

PetCare AI has evolved from a Qwen-based prototype into an integrated assistant with RAG, specialist coordination, persistent user and pet information, MCP tools and pet image classification.

The final increment is prepared for demonstration. The recorded evidence includes three completed comparative evaluations, ten end-to-end scenarios with nine Pass and one Partial, and 308 passing automated tests with 24 passing subtests and no failures. The results show practical benefits from the new AI capabilities while identifying limits in grounding, service availability and evaluation coverage.

The agreed technical Sprint Goal has been achieved. All nine Trello cards are recorded as complete, and no core feature is blocked or deferred. The evaluation findings and retrospective lessons document the final sprint outcome.

## 14. Supporting Documentation

### Sprint 3 Artifacts

- [Sprint 3 Backlog](SPRINT_3_BACKLOG.md)
- [Sprint 3 Comparative Evaluation](SPRINT_3_COMPARISON.md)
- [Sprint 3 End-to-End Evaluation and Regression Testing](SPRINT_3_EVALUATION.md)
- [Sprint 3 Evaluation Notebook](../../notebooks/Sprint_3_Evaluation.ipynb)
- [Evaluation Results](../../evaluation/results/)

### Technical Documentation

- [Architecture](../ARCHITECTURE.md)
- [RAG Documentation](../RAG_DOCUMENTATION.md)
- [A2A and Deep Agents](../A2A_AND_DEEP_AGENTS.md)
- [Image Classification](../image_classification.md)
- [MCP Integration](../MCP_INTEGRATION.md)
- [Database Documentation](../DATABASE_DOCUMENTATION.md)
- [Setup Guide](../SETUP.md)
- [README](../../README.md)

### Product Documentation

- [Product Vision](../PRODUCT_VISION.md)
- [Product Backlog](../PRODUCT_BACKLOG.md)
