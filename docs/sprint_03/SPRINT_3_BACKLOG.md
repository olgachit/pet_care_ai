# Sprint 3 Backlog — PetCare AI

## 1. Sprint Information

| Field | Details |
|---|---|
| Project | PetCare AI |
| Course | Neural Networks — Metropolia University of Applied Sciences |
| Sprint | Sprint 3 (Final Sprint) |
| Start Date | 19 November 2026 |
| End Date | 7 December 2026 |
| Sprint Review | 7 December 2026 |
| Scrum Master | Dinal Maha Vidanelage |
| Product Owner | Sandip Ranjit |
| Developers | Twe He Gam Aung, Sandip Ranjit, Dinal Maha Vidanelage, Olga Chitembo |

## 2. Sprint Goal

By the Week 8 review, a pet owner can use the PetCare AI Streamlit assistant to get care guidance backed by trusted sources and complete requests that require more than one specialist or tool. We will also fine-tune and evaluate a model for a defined PetCare AI task and demonstrate that the existing login, pet profiles, breed search, nutrition, database and MCP workflows still work.

The final increment extends the existing application with source-supported answers, specialist coordination and image-based breed identification. The objective is to provide additional value to pet owners without replacing the functionality developed during the previous sprints.

## 3. Sprint 2 Baseline and Scope

Sprint 3 builds on the integrated Qwen assistant, Streamlit interface, external breed APIs, nutrition and compatibility tools, MCP client/server workflow, SQLite database, authentication, pet profiles, conversation history, caching and automated tests developed in Sprints 1 and 2.

The Sprint 2 evaluation identified unsupported recommendations, inconsistent tool verification and unclear MCP failure messages. These findings inform the Sprint 3 priorities for answer grounding, error handling and regression testing. The optional image classification feature deferred from Sprint 2 is included in the final increment.

Following the lecturer's clarification that Qwen fine-tuning was optional, the model improvement task focuses on partial fine-tuning of ResNet-18 for pet breed classification. The Qwen assistant remains in use for conversational tasks. The written deliverables specify Qwen fine-tuning; the ResNet-18 comparison represents the agreed scope adaptation rather than a Qwen fine-tuning experiment.

**References:** [Product Backlog](../PRODUCT_BACKLOG.md), [Sprint 2 Backlog](../sprint_02/SPRINT_2_BACKLOG.md), [Sprint 2 Review and Retrospective](../sprint_02/SPRINT_2_REVIEW_and_RETROSPECTIVE.md).

## 4. Scrum Team and Responsibilities

| Member | Role | Main Assigned Work |
|---|---|---|
| Dinal Maha Vidanelage | Scrum Master / Developer | Sprint coordination, comparative evaluation, end-to-end testing, regression fixes and Scrum documentation; cards #6–#9 |
| Sandip Ranjit | Product Owner / Developer | Product priorities, multi-agent backend, Streamlit integration, testing and final fixes; cards #3, #4, #6, #8 |
| Olga Chitembo | Developer | RAG knowledge base, retrieval integration, source citations and testing; cards #1, #2, #6 |
| Twe He Gam Aung | Developer | Image classification, ResNet-18 fine-tuning, testing and final fixes; cards #5, #6, #8 |

All four members contributed to technical implementation and testing. The Scrum Master supported coordination and obstacle resolution, while the Product Owner maintained product priorities and scope.

## 5. Sprint Planning and Backlog

### 5.1 Planning Approach

The backlog reflects the final sprint requirements, the Sprint 2 evaluation findings, the deferred image classification feature and the existing product architecture. High-priority work focuses on RAG, specialist coordination and regression testing. Image classification, end-to-end evaluation, final fixes and Scrum documentation are recorded as medium priority in Trello but remain part of the final delivery scope.

The work is divided into parallel RAG, multi-agent and image classification workstreams, followed by shared integration, comparative evaluation and regression testing. The task sequence and dependencies below are reconstructed from the Trello cards, planning requirements and implementation records; a separate planning meeting date and formal task estimates were not recorded. No specific Sprint 2 Jigsaw feedback beyond the recorded evaluation findings is available.

### 5.2 Sprint Backlog

The table follows the final sprint backlog format. Card titles and priorities are retained from Trello. The status column records the final Trello outcome and distinguishes limitations in acceptance verification where applicable.

| PBI | Tasks | Owner(s) | Dependencies | Status | Acceptance evidence |
|---|---|---|---|---|---|
| #1 — Build a trusted pet-care RAG knowledge base (High; PB-22) | Select trusted documents; retain source metadata; ingest and chunk text; generate embeddings; build and document the vector index; test representative retrievals. | Olga Chitembo | Knowledge sources, embedding model and vector storage | Done | [RAG documentation](../RAG_DOCUMENTATION.md); [evaluation notebook](../../notebooks/Sprint_3_Evaluation.ipynb) |
| #2 — Integrate RAG answers and source citations (High; PB-22, PB-25) | Supply retrieved chunks to the LLM; display sources in Streamlit; verify a supported question; check missing or irrelevant evidence. | Olga Chitembo | #1, existing Qwen assistant and Streamlit | Done | E-06 and E-07 in [Sprint 3 Evaluation](SPRINT_3_EVALUATION.md); [RAG comparison](SPRINT_3_COMPARISON.md) |
| #3 — Implement multi-agent planning and delegation (BE) (High; new capability) | Define specialist roles and tools; implement routing and coordination; connect existing tools and MCP; record specialist calls and test failure handling. | Sandip Ranjit | Existing tools, MCP and specialist services; #1–#2 for knowledge-based requests | Done | [A2A and Deep Agents](../A2A_AND_DEEP_AGENTS.md); [agent comparison](SPRINT_3_COMPARISON.md); [coordination tests](../../tests/a2a/test_concierge_coordination.py) |
| #4 — Integrate multi-agent workflows into Streamlit (FE) (High; PB-08, PB-11, PB-18 and multi-agent capability) | Connect the chat to the coordinator; pass relevant pet context; display a combined response and sources; preserve history; test multi-part requests and unavailable services. | Sandip Ranjit | #3, Streamlit, authentication, pet profiles and conversation persistence | Done | E-08 demonstrates a combined request; E-09 verifies recovery with a scripted model. The outage response was verified with scripted tests rather than a full browser retest. [Sprint 3 Evaluation](SPRINT_3_EVALUATION.md) |
| #5 — Pet Image Classification and Fine-tuning ResNet18 (Medium; PB-24, revised PB-23) | Prepare pet breed data; train a classification head; partially fine-tune ResNet-18; integrate image detection and classification; compare checkpoints on held-out images. | Twe He Gam Aung | Oxford-IIIT Pet dataset, pretrained checkpoint, GPU access and application vision service | Done | [Image classification documentation](../image_classification.md); [training notebook](../../notebooks/PetCare_ResNet18_Training.ipynb); E-10 and [comparison results](SPRINT_3_COMPARISON.md) |
| #6 — Expand unit tests and run regression checks (High; PB-21, PB-27) | Extend existing tests for retrieval, routing, validation, MCP and vision; check existing workflows; correct regressions; run and record the full suite. | All four developers | Existing test suite; #1–#5 for final integration checks | Done | [Function tests and regression report](SPRINT_3_EVALUATION.md); [test suite](../../tests/); [final results](../../evaluation/screenshots/regression/final_test_results.png) |
| #7 — Complete safety and end-to-end evaluation (Medium; PB-10, PB-12, PB-16, PB-25–PB-27) | Verify earlier workflows, grounded answers, missing data, coordinated requests and tool failures; perform paired comparisons; record actual responses, traces, ratings and limitations. | Dinal Maha Vidanelage | #1–#6, model access, test inputs and specialist services | Done | Ten formal end-to-end scenarios: 9 Pass, 1 Partial, 0 Fail; three comparative evaluations completed. Not every original safety subcase is separately evidenced. [Evaluation](SPRINT_3_EVALUATION.md); [Comparison](SPRINT_3_COMPARISON.md) |
| #8 — Fix issues and finalize setup documentation (Medium; PB-26, PB-27) | Resolve critical defects and integration conflicts; update setup, configuration and module references; document limitations and link results. | Twe He Gam Aung, Dinal Maha Vidanelage, Sandip Ranjit | #1–#7 and final integrated code | Done | [Regression report](SPRINT_3_EVALUATION.md); [README](../../README.md); [Setup](../SETUP.md) |
| #9 — Conduct Sprint 3 Review and Retrospective (Medium) | Prepare review evidence and demonstration; summarize model comparisons and testing; document lessons and improvement actions. | Dinal Maha Vidanelage | #1–#8 and final presentation | Done | [Sprint 3 Review and Retrospective](SPRINT_3_REVIEW_and_RETROSPECTIVE.md); review evidence and demonstration scenarios documented |

### 5.3 Sprint Backlog Summary

| Status | Cards |
|---|---:|
| Completed in Trello | 9 |
| Blocked or deferred | 0 |
| Total | 9 |

Completed status reflects the final sprint documentation record. Verification evidence is documented separately.

Formal task estimates were not available in the supplied sprint records.

## 6. Timeline and Milestones

| Period | Planned Focus | Expected Milestone |
|---|---|---|
| Weeks 5–6 | Knowledge sources, ingestion, chunking, embeddings, vector index and retrieval integration | RAG knowledge base and source-supported answers |
| Weeks 6–7 | Specialist roles, routing, A2A coordination, MCP tools and Streamlit integration | Working multi-agent workflow |
| Week 8 | Complete image classification fine-tuning, paired comparisons, integration, regression checks, fixes and documentation | Final working application and review-ready evidence |

These are the planning milestones specified for the final sprint. Independent development tasks could proceed in parallel, with shared dependencies resolved before final system verification.

## 7. Acceptance Criteria and Comparative Evaluation Plan

| Evaluation | Selected Inputs and Conditions | Success Criteria | Supporting Evidence |
|---|---|---|---|
| Without RAG vs. with RAG | Five questions on Finnish pet registration, puppy purchases, vaccination, care requirements and a missing Canadian jurisdiction; same inputs within three model/runtime configurations. | Relevant retrieved context, supported answers, clear acknowledgment of missing evidence; record Pass/Partial/Fail and elapsed time. | [Comparative evaluation](SPRINT_3_COMPARISON.md) |
| Single agent vs. multi-agent | Five requests covering breed, health, budget, combined travel/budget and incomplete budget information; same hosted Qwen model. | Correct and complete results, appropriate delegation, valid tool execution and clear handling of missing inputs; record coordination traces and elapsed time. | [Comparative evaluation](SPRINT_3_COMPARISON.md) |
| Baseline vs. fine-tuned ResNet-18 | Same 3,669 held-out Oxford-IIIT Pet images, preprocessing, batch size and GPU. | Measure Top-1 and Top-3 accuracy, test loss and inference time; compare both checkpoints without requiring an improvement as a condition of completion. | [Training notebook](../../notebooks/PetCare_ResNet18_Training.ipynb); [comparative evaluation](SPRINT_3_COMPARISON.md) |
| End-to-end and regression testing | Ten scenarios across existing and new features, including Streamlit MCP calls, missing evidence, specialist failure and image classification; existing and expanded unit tests. | Verify expected behavior against observed responses, tools or sources; record outcomes and fix regressions; document unverified cases. | [Sprint 3 Evaluation](SPRINT_3_EVALUATION.md) |

The comparisons use paired inputs within each experiment. RAG and agent assessments use representative normal and difficult cases; the classifier uses a separate held-out dataset. The detailed reports record configuration differences, actual outputs and limitations. Improved scores are not required for a valid comparison.

## 8. Scrum Coordination, Dependencies and Risks

The team used Trello for task assignment and progress tracking, four Google Meet meetings for team coordination, daily WhatsApp communication and additional discussions during course project sessions.

The parallel workstreams reduced direct development dependencies, but final integration depended on common agent interfaces, module paths, MCP tools and the Streamlit workflow. The following challenges and responses were recorded during implementation and evaluation.

| Risk / Challenge | Impact | Response |
|---|---|---|
| External API rate limits and inference latency | Interrupted RAG evaluations and variable execution times | Preserved failed runs, separated diagnostic retries and used intervals between multi-agent requests |
| Limited fine-tuning time and compute | Risk of an oversized language-model training task | Focused on partial ResNet-18 fine-tuning for a defined classification task; used Colab GPU and a held-out test set |
| Growing complexity as new capabilities were integrated | Individual features could work in isolation while a full request still produced an incomplete answer | Paired focused tests with end-to-end checks and reviewed tool calls, retrieved sources and final answers |
| Unavailable MCP or A2A services | Incomplete answers or interrupted coordination | Added fallback tests and corrected specialist failure handling; retained Windows MCP limitation in the report |
| Irrelevant retrieval or unsupported generated claims | Reduced answer reliability | Assessed grounding and missing evidence separately and documented limitations |

## 9. Definition of Done

A backlog item satisfies the team's Definition of Done when:

- The agreed functionality is implemented and integrated into the application.
- Appropriate validation and error handling are provided.
- Relevant unit, integration and end-to-end tests are completed.
- Comparative evaluation is completed where applicable.
- Technical documentation and reproducible supporting evidence are committed to GitHub, including setup and usage instructions.
- Working functionality is available for demonstration.
- Known limitations are documented, and unverified acceptance criteria are not marked as fully verified.

The final increment, evaluation evidence and review documentation are available. Backlog completion is recorded separately from limitations in acceptance verification.

## 10. Sprint Outcome

The agreed Sprint 3 technical scope has been implemented: RAG, multi-agent coordination, pet image classification and partial ResNet-18 fine-tuning. The existing Qwen assistant and earlier application workflows remain integrated.

The final evaluation records 9 Pass, 1 Partial and 0 Fail across ten end-to-end scenarios. The automated test suite reported 308 passing tests and 24 passing subtests, with no failures. The three paired comparisons are documented with actual results and limitations. All agreed core implementation work is complete, with no blocked or deferred core features. Verification limitations are documented in the evaluation reports.

## 11. Related Documentation

- [Sprint 3 Review and Retrospective](SPRINT_3_REVIEW_and_RETROSPECTIVE.md)
- [Sprint 3 Comparative Evaluation](SPRINT_3_COMPARISON.md)
- [Sprint 3 End-to-End Evaluation and Regression Testing](SPRINT_3_EVALUATION.md)
- [Sprint 3 Evaluation Notebook](../../notebooks/Sprint_3_Evaluation.ipynb)
- [Architecture](../ARCHITECTURE.md), [MCP Integration](../MCP_INTEGRATION.md), [RAG Documentation](../RAG_DOCUMENTATION.md), [A2A and Deep Agents](../A2A_AND_DEEP_AGENTS.md), [Image Classification](../image_classification.md)
- [Product Vision](../PRODUCT_VISION.md), [Product Backlog](../PRODUCT_BACKLOG.md), [Setup Guide](../SETUP.md)
