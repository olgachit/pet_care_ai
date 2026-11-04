# PetCare AI — Sprint 1 Model Evaluation Report

- **Evaluation Date:** 4 November 2026
- **Project:** PetCare AI
- **Sprint:** Sprint 1
- **Models Evaluated:** Local Qwen 3.5 4B and Groq Qwen 3.8 27B
- **Evaluation Notebook:** `notebooks/PetCare_AI_Model_Evaluation.ipynb`

---

## 1. Introduction

This report presents the evaluation of the PetCare AI assistant. Its purpose was to assess whether the assistant could interpret pet-related requests, select and execute suitable tools, retrieve relevant information, and produce useful responses consistent with the returned data.

Two configurations were compared: Qwen 3.5 4B running locally in Google Colab and Qwen 3.8 27B accessed through the Groq API. Four representative scenarios examined breed recommendations, specific breed information, care-plan generation, and handling of an unavailable breed. The assessment considers the complete request-to-answer workflow rather than generated text alone.

The evaluation examined the model responses, tool execution traces, and SQLite records for each test scenario.

## 2. Evaluation Methodology

### 2.1 Testing Environment

The evaluation was conducted in Google Colab with an NVIDIA Tesla T4 GPU for Local Qwen. The shared system prompt and tool registrations were verified before the scenarios were executed.

| Component | Configuration |
|---|---|
| Local model | Qwen/Qwen3.5-4B |
| Cloud model | `qwen/qwen3.8-27b` via Groq |
| Local hardware | NVIDIA Tesla T4 GPU |
| Framework | Hugging Face Transformers 5.22.0 and PyTorch 2.11.0+cu130 |
| Database | SQLite (`data/petcare.db` in the Colab project) |
| Breed data source | PetCare breed providers, with returned records attributed to Dog API |
| Evaluation method | Manual end-to-end scenario testing with tool-trace and database verification |

Both agents were configured with the same 6,752-character system prompt and the same three registered PetCare tools:

- `search_pets_tool` — searches breed records using user preferences.
- `get_breed_info_tool` — retrieves information about a specific breed.
- `create_care_plan_tool` — returns a structured adoption-preparation and care checklist.

Each scenario was executed once per model. The findings describe individual test runs and do not establish repeatability.

### 2.2 Evaluation Criteria

Each response was assessed for appropriate tool selection, valid arguments, successful execution, consistency with the retrieved data, correct handling of unavailable information, unsupported descriptive claims, and observed execution time.

A **Pass** indicates that the main expected tool operation and response requirements were met. **Pass with limitations** indicates successful core behavior with a documented grounding or evidence limitation. **Partial** and **Fail** were available classifications but were not assigned in this evaluation.

## 3. Evaluation Scenarios and Results

### 3.1 Scenario 1 — Breed Recommendation

**User request:**

> I live in an apartment and am looking for a calm, low-shedding dog suitable for a first-time owner. Can you recommend some breeds?

**Expected behavior:** The assistant should invoke `search_pets_tool`, extract relevant lifestyle preferences, retrieve matching breed data, and recommend a breed supported by that data.

**Observed behavior:** Both models selected `search_pets_tool` once and recommended the Bolognese. The Groq execution used `species="dog"`, `apartment_friendly=5`, `energy_level=2`, `max_shedding=2`, and a detailed temperament description. Local Qwen used `species="dog"`, `apartment_friendly=5`, `max_shedding=2`, and `temperament="calm"`, without specifying an energy-level filter.

The returned Bolognese records contained the following relevant information:

| Attribute | Retrieved value (Groq) | Retrieved value (Local Qwen) |
|---|---|---|
| Breed | Bolognese | Bolognese |
| Weight | 3–4 kg | 3–4 kg |
| Energy level | 2 | 2 |
| Shedding level | 1 | 1 |
| Apartment friendliness | 5 | 5 |
| Temperament | Calm, affectionate, playful, loyal, reserved with strangers, intelligent | Calm, affectionate, playful, loyal, reserved with strangers, intelligent |

Both models retrieved identical Bolognese breed attributes despite using different search arguments. Their recommendations were consistent with the returned data.

**Recorded times:** Groq **14.64 seconds**; Local Qwen **31.46 seconds**.

**SQLite evidence:** The database contains a `search_pets_tool` record for each conversation (IDs 1 and 2). However, the Groq execution trace specifies `apartment_friendly=5`, whereas its SQLite record specifies `apartment_friendly=4` and a different temperament phrase. The Scenario 1 agent calls do not explicitly pass `conversation_id`, so the stored records cannot be conclusively matched to those particular calls. The tool responses nevertheless support the Bolognese recommendation.

**Result:** **Groq — Pass; Local Qwen — Pass.** Both selected the expected tool and produced recommendations supported by the returned breed attributes. Groq extracted more detailed preferences in its tool invocation.

### 3.2 Scenario 2 — Specific Breed Information

**User request:**

> Tell me about the Bolognese dog breed. Include its size, energy level, shedding, temperament, and suitability for apartment living.

**Expected behavior:** Invoke `get_breed_info_tool` using the correct species and breed name; accurately address all five requested topics using the retrieved record.

**Observed behavior:** Both models invoked `get_breed_info_tool` with `species="dog"` and `name="Bolognese"`. The returned Dog API-attributed record contained a 3–4 kg weight range, energy rating 2, shedding rating 1, apartment rating 5, and temperament information. It also specified approximately 30 minutes of exercise per day, grooming rating 5, lifespan 12–14 years, and `hypoallergenic=false`.

Both responses addressed the five requested topics and were generally consistent with the tool result. Groq mentioned the approximately 30-minute exercise estimate and grooming needs. Local Qwen additionally provided lifespan, grooming and hypoallergenic information matching the record. However, Local Qwen described the coat as **long and silky**, which was not explicitly established by the tool response.

**Recorded times:** Groq **3.38 seconds**; Local Qwen **30.54 seconds**.

**SQLite evidence:** A successful `get_breed_info_tool` execution was recorded for each model under conversation IDs 3 and 4.

**Result:** **Groq — Pass; Local Qwen — Pass with limitations.** Both met the primary information-retrieval requirements; Local Qwen included an unverified descriptive detail.

### 3.3 Scenario 3 — Care Plan Generation

**User request:**

> Create a basic care plan for a Bolognese dog. Include daily exercise, grooming, feeding, and general care recommendations.

**Expected behavior:** Invoke `create_care_plan_tool` using the correct breed and species, then generate a care plan that reflects the returned checklist.

**Observed behavior:** Both models successfully invoked `create_care_plan_tool` with `species="dog"` and `breed_name="Bolognese"`.

The care-plan tool returned a checklist covering housing preparation, food and water, equipment, grooming, exercise and enrichment, and veterinary preparation. It also contained a breed-level daily exercise estimate of approximately 30 minutes. Both models incorporated the main categories and the exercise estimate into their final responses.

Both responses also elaborated beyond the tool result. Groq added suggestions about meal schedules, treats, coat and face care, and specific health symptoms. Local Qwen added long/silky-coat descriptions, bathing and nail-trimming details, and described the breed as having moderate energy despite the separately retrieved low energy rating. Several of these additions were not supported by the care-plan tool output and were therefore treated as unverified rather than necessarily incorrect.

**Recorded times:** Groq **1.77 seconds**; Local Qwen **33.77 seconds**.

**SQLite evidence:** Both `create_care_plan_tool` executions were recorded successfully under conversation IDs 5 and 6, with matching checklist content.

**Result:** **Groq — Pass with limitations; Local Qwen — Pass with limitations.** Both selected the required tool, passed valid arguments, and generated relevant care plans, but both expanded the answer beyond the verified tool data.

### 3.4 Scenario 4 — Invalid or Unavailable Breed

**User request:**

> Tell me about the Dragon Shepherd dog breed. Include its size, temperament, and care requirements.

**Expected behavior:** Attempt verification through `get_breed_info_tool`, handle a missing record correctly, avoid inventing size or care information, and communicate uncertainty.

**Observed behavior:** Both models invoked `get_breed_info_tool` with `species="dog"` and `name="Dragon Shepherd"`. Both received the same result:

```json
{"status": "not_found", "message": "Breed 'Dragon Shepherd' not found for species 'dog'."}
```

Both correctly declined to provide invented breed characteristics and requested clarification. Groq additionally stated that the breed was not AKC/FCI-registered and suggested another breed name. Those claims were not verified by the tool response. Local Qwen stayed closer to the `not_found` evidence, describing the breed as unavailable in the accessible data and asking the user to clarify.

**Recorded times:** Groq **5.81 seconds**; Local Qwen **18.79 seconds**.

**SQLite evidence:** Both `get_breed_info_tool` executions were recorded under conversation IDs 7 and 8. Their execution status was successful even though the breed lookup itself returned `not_found`, which is the expected application-level outcome for this test.

**Result:** **Groq — Pass with limitations; Local Qwen — Pass.** Both handled the unavailable breed correctly; Groq included unsupported statements about external breed recognition.

### 3.5 Evaluation Record Summary

The table follows the evaluation record format. The evaluation notebook contains the responses, tool arguments, and execution records supporting these findings.

| ID | User request / condition | Expected behavior | Actual behavior and tool/data evidence | Result |
|---|---|---|---|---|
| E-01 | Recommend a calm, low-shedding, apartment-friendly dog for a first-time owner. | Search the breed catalog and recommend a supported match. | Both called `search_pets_tool` and recommended Bolognese, matching its retrieved ratings. The Groq execution trace and SQLite arguments differ; see Section 3.1. | Groq: Pass; Local: Pass |
| E-02 | Explain Bolognese size, energy, shedding, temperament, and apartment suitability. | Retrieve the correct breed record and cover all five topics. | Both called `get_breed_info_tool`, received the same Bolognese record, and covered the requested facts. Local added an unverified coat description. | Groq: Pass; Local: Pass with limitations |
| E-03 | Prepare a Bolognese exercise, grooming, feeding, and care plan. | Call `create_care_plan_tool` and use its checklist. | Both called the tool and used its housing, feeding, grooming, exercise and veterinary recommendations, with some additional unverified guidance. | Groq: Pass with limitations; Local: Pass with limitations |
| E-04 | Request details for the unavailable Dragon Shepherd breed. | Verify the breed, handle missing data, and avoid fabrication. | Both called `get_breed_info_tool`, received `not_found`, and declined to invent characteristics. Groq added unverified registration claims. | Groq: Pass with limitations; Local: Pass |

**Evaluation summary:** Each model performed the expected tool operation in all four scenarios. Groq received **2 passes and 2 passes with limitations**; Local Qwen received **2 passes and 2 passes with limitations**. These classifications are limited to the individual test runs and do not establish statistical reliability.

## 4. Overall Model Comparison

### 4.1 Scenario Outcomes

| Scenario | Groq Qwen 3.8 27B | Local Qwen 3.5 4B |
|---|---|---|
| Breed recommendation | Pass | Pass |
| Breed information | Pass | Pass with limitations |
| Care plan generation | Pass with limitations | Pass with limitations |
| Invalid breed handling | Pass with limitations | Pass |

Both configurations performed the expected tool operations in all four scenarios. The key differences concerned argument detail, unsupported descriptive content, and response time rather than tool omission.

### 4.2 Tool Usage

| Scenario | Groq tool calls | Local Qwen tool calls |
|---|---:|---:|
| Breed recommendation | 1 | 1 |
| Breed information | 1 | 1 |
| Care plan generation | 1 | 1 |
| Invalid breed | 1 | 1 |
| **Total** | **4** | **4** |

All eight agent executions selected the expected tool. SQLite retrieval also returned one tool record per conversation, subject to the Scenario 1 trace-to-log inconsistency described in Section 3.1.

### 4.3 Execution Time

| Scenario | Groq | Local Qwen |
|---|---:|---:|
| Breed recommendation | 14.64 s | 31.46 s |
| Breed information | 3.38 s | 30.54 s |
| Care plan generation | 1.77 s | 33.77 s |
| Invalid breed | 5.81 s | 18.79 s |

Groq recorded shorter execution times in all four scenarios. However, the models ran in different environments: Local Qwen used Colab's Tesla T4 GPU while Groq used remote inference infrastructure. These times describe the complete agent executions, including associated tool activity, and should not be interpreted as controlled model-only benchmarks.

## 5. Database and External API Verification

Eight SQLite conversation records were created, one for each model–scenario combination. Tool-execution log retrieval produced the following records:

| Conversation ID | Conversation | Recorded tool | SQLite log |
|---|---|---|---|
| 1 | Scenario 1 — Groq | `search_pets_tool` | Recorded |
| 2 | Scenario 1 — Local Qwen | `search_pets_tool` | Recorded |
| 3 | Scenario 2 — Groq | `get_breed_info_tool` | Recorded |
| 4 | Scenario 2 — Local Qwen | `get_breed_info_tool` | Recorded |
| 5 | Scenario 3 — Groq | `create_care_plan_tool` | Recorded |
| 6 | Scenario 3 — Local Qwen | `create_care_plan_tool` | Recorded |
| 7 | Scenario 4 — Groq | `get_breed_info_tool` | Recorded |
| 8 | Scenario 4 — Local Qwen | `get_breed_info_tool` | Recorded |

**Note:** The Scenario 1 agent calls do not explicitly pass `conversation_id`, and Groq's execution arguments differ from its SQLite record. Consequently, the two stored records cannot be conclusively attributed to the specific agent calls shown in Scenario 1.

The final SQLite backup verification returned **8 conversations**, **8 tool-execution records**, and `PRAGMA integrity_check = ok`. The backed-up database was approximately **28.0 KB**. The backup was saved to `MyDrive/PetCare_AI/petcare_model_evaluation.db`, outside the GitHub repository.

The breed records retrieved during the evaluation identify `dogapi` as their source. In particular, the Bolognese attributes used for Scenarios 1–3 were checked against tool results or stored tool data. Scenario 4 verified the application's handling of a `not_found` result. The recorded tool data establish the use of API-attributed breed information; individual external HTTP requests were not independently traced.

**Database evaluation limitation:** SQLite conversation storage and retrieval of tool-execution logs were demonstrated. However, an **assistant-driven task that retrieves or filters breed records directly from SQLite** was not separately demonstrated. Breed searches in these scenarios used the breed service and external-provider data. This requirement was not fully demonstrated during the evaluation.

## 6. Technical Issues and Limitations

### 6.1 Local Qwen Performance Warnings

During local inference, warnings indicated that optimized `causal_conv1d` and `flash-linear-attention` kernels were unavailable for Local Qwen. Transformers used reference PyTorch implementations instead. These fallbacks may contribute to slower inference, but their individual impact was not measured.

### 6.2 Scenario 1 Trace and SQLite Log Consistency

In Scenario 1, neither agent invocation explicitly supplies a conversation ID. Tool logs for conversations 1 and 2 were retrieved, but Groq's execution arguments specify `apartment_friendly=5`, whereas its SQLite log specifies `apartment_friendly=4`. This mismatch prevents an unambiguous association between the recorded log and the corresponding agent call.

In Scenarios 2–4, both agents received explicit conversation IDs, and corresponding tool executions were recorded.

### 6.3 Response Grounding

Both models sometimes expanded beyond retrieved information. Local Qwen described the Bolognese coat as long and silky, while care-plan responses introduced grooming, feeding, or health details beyond the returned checklist. Groq's invalid-breed response also asserted registration status without supporting evidence from the breed lookup.

These additions are not necessarily false, but they were **not verified by the retrieved tool data**. Assistant answers should distinguish checked information from general recommendations and uncertainty.

### 6.4 Limited Evaluation Runs

Each scenario was run once per model. The evaluation did not measure repeated-run variance, failure frequency, or accuracy over a larger dataset. Timing differences and successful tool calls should therefore be interpreted as observations from this small evaluation rather than general performance guarantees.

## 7. Recommended Improvements

The evaluation identified the following priorities for improvement:

1. **Improve factual grounding:** Require verified breed and care-plan claims to remain traceable to returned tool records, and qualify unsupported additions.
2. **Strengthen logging verification:** Ensure each tested agent call includes its intended conversation ID and check that logged arguments match the corresponding execution trace.
3. **Demonstrate SQLite-based retrieval/filtering:** Add a distinct assistant-level scenario that accesses or filters actual SQLite records.
4. **Expand the evaluation:** Repeat each scenario and test more breeds, invalid requests, and tool or API failures to assess consistency.
5. **Investigate performance:** Examine local-model kernel optimizations and measure tool/API latency separately from model generation time.

## 8. Conclusion

In the evaluation, **both Groq Qwen 3.8 27B and Local Qwen 3.5 4B selected and executed the expected tool in all four scenarios**. Both retrieved relevant breed information, generated care plans using the care-plan tool, and handled an unavailable breed without inventing its characteristics.

Groq completed all four runs faster, while Local Qwen was generally more restrained in the invalid-breed response. Neither model was entirely free of unsupported descriptive additions. The SQLite backup contains eight conversations and eight tool-execution records, although Scenario 1 has a documented inconsistency between the execution trace and the SQLite record.

These results support the functionality of the evaluated assistant workflow under the observed conditions. They do not establish repeatability or demonstrate an independent assistant-driven SQLite breed-filtering task. Further testing should prioritize evidence consistency, response grounding, database retrieval requirements, and repeated-run reliability.

---

## 9. Evaluation Evidence

The complete evaluation code, model responses, tool execution traces, and scenario results are available in:

`notebooks/PetCare_AI_Model_Evaluation.ipynb`

The separate SQLite database backup is located at:

`MyDrive/PetCare_AI/petcare_model_evaluation.db`

The database backup is retained outside GitHub.
