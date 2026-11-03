# PetCare AI — Sprint 1 Model Evaluation Report

- **Evaluation Date:** 3 November 2026
- **Project:** PetCare AI
- **Sprint:** Sprint 1
- **Models Evaluated:** Local Qwen 3.5 4B and Groq Qwen 3.8 27B
- **Evaluation Notebook:** `notebooks/PetCare_AI_Model_Evaluation.ipynb`

---

## 1. Introduction

This report presents the evaluation of the PetCare AI assistant developed during Sprint 1. The main objective was to assess whether the assistant could understand pet-related requests, select appropriate tools, retrieve relevant information, and generate accurate and useful responses.

Two model configurations were evaluated: Qwen 3.5 4B, running locally in Google Colab, and Qwen 3.8 27B, accessed through the Groq API.

The evaluation focused on the complete assistant workflow rather than only the quality of generated text. Four representative scenarios were executed to examine tool selection, argument extraction, tool execution, factual accuracy, error handling, and execution time.

## 2. Evaluation Methodology

### 2.1 Testing Environment

The evaluation was conducted in Google Colab using an NVIDIA Tesla T4 GPU for the local model.

The following configurations were used:

| Component | Configuration |
|---|---|
| Local model | Qwen 3.5 4B |
| Cloud model | Qwen 3.8 27B via Groq |
| Local hardware | NVIDIA Tesla T4 GPU |
| Framework | Hugging Face Transformers and PyTorch |
| Database | SQLite |
| External data source | Dog API through PetCare providers |
| Evaluation method | Manual end-to-end scenario testing |

Both models received identical test questions and shared the same system prompt and registered PetCare tools.

The three available tools were:

- `search_pets_tool` — Searches available breed data using user preferences.
- `get_breed_info_tool` — Retrieves information about a specific breed.
- `create_care_plan_tool` — Generates a structured pet care and adoption preparation checklist.

Each scenario was executed once per model. Their responses, tool calls, returned data, and execution times were recorded and compared.

### 2.2 Evaluation Criteria

The evaluation considered whether each model:

1. Selected the appropriate tool for the request.
2. Extracted valid and relevant tool arguments.
3. Executed the tool successfully.
4. Generated responses consistent with returned data.
5. Handled invalid or missing information appropriately.
6. Avoided unsupported factual claims.
7. Completed the task within a reasonable execution time.

Results were classified as **Pass**, **Partial**, or **Fail**. A Pass with limitations indicates that the main task was completed but additional limitations were identified.

## 3. Evaluation Scenarios and Results

### 3.1 Scenario 1 — Breed Recommendation

**User request:**

> I live in an apartment and am looking for a calm, low-shedding dog suitable for a first-time owner. Can you recommend some breeds?

**Expected behavior:** The assistant should invoke `search_pets_tool`, extract appropriate lifestyle preferences, retrieve matching breed records, and recommend breeds supported by the returned data.

**Observed behavior:**

Both models successfully selected `search_pets_tool` and returned the Bolognese breed.

Groq extracted more detailed search arguments, including an energy level of 2, a maximum shedding level of 2, an apartment-friendliness threshold of 4, and a descriptive temperament preference.

Local Qwen used an apartment-friendliness threshold of 5, a maximum shedding level of 2, and the temperament value `calm`, without specifying energy level.

The returned Bolognese record contained the following relevant information:

| Attribute | Retrieved value |
|---|---|
| Breed | Bolognese |
| Weight | 3–4 kg |
| Energy level | 2 |
| Shedding level | 1 |
| Apartment friendliness | 5 |
| Temperament | Calm, affectionate, playful, loyal, reserved with strangers, intelligent |

Both models generated relevant recommendations based on this data.

Groq completed the task in 14.27 seconds, compared with 43.94 seconds for Local Qwen.

**Result:** Both models passed. Groq demonstrated more detailed argument extraction, while both models successfully retrieved and used relevant breed information.

### 3.2 Scenario 2 — Specific Breed Information

**User request:**

> Tell me about the Bolognese dog breed. Include its size, energy level, shedding, temperament, and suitability for apartment living.

**Expected behavior:** The assistant should invoke `get_breed_info_tool` with the correct breed name and species, retrieve the breed record, and accurately cover all five requested topics.

**Observed behavior:**

Both models selected `get_breed_info_tool` and used identical arguments:

- `species="dog"`
- `name="Bolognese"`

The tool returned information including a weight of 3–4 kg, energy rating of 2, shedding rating of 1, apartment-friendliness rating of 5, and a temperament description.

Both responses covered the requested information and were generally consistent with the retrieved data.

Groq additionally discussed grooming needs, exercise requirements, and hypoallergenic status. Local Qwen included lifespan information, grooming requirements, and hypoallergenic status.

However, both models described the Bolognese coat as silky, a detail not explicitly verified by the retrieved tool data.

Groq completed the task in 3.32 seconds, while Local Qwen required 26.32 seconds.

**Result:** Both models passed the main requirements. The inclusion of additional descriptive details not verified by the tool data was recorded as a limitation.

### 3.3 Scenario 3 — Care Plan Generation

**User request:**

> Create a basic care plan for a Bolognese dog. Include daily exercise, grooming, feeding, and general care recommendations.

**Expected behavior:** The assistant should invoke `create_care_plan_tool` using the appropriate species and breed name, then generate a care plan informed by its returned checklist and breed information.

**Observed behavior:**

Groq generated a detailed care plan without invoking any tool. The response covered exercise, feeding, grooming, health, and general care. However, its recommendations were not verified against the care-plan tool output.

Groq also suggested moderate-to-high-intensity exercise despite the breed's previously retrieved low energy rating.

Local Qwen correctly invoked `create_care_plan_tool` using:

- `species="dog"`
- `breed_name="Bolognese"`

The tool executed successfully and returned a structured checklist. Local Qwen incorporated the returned information into its response, covering housing, feeding, grooming, exercise, and veterinary care.

Some additional descriptive details, including the breed's coat characteristics, were not explicitly verified by the displayed tool result.

Groq completed the scenario in 2.12 seconds, while Local Qwen required 36.39 seconds.

**Result:**

- **Groq — Partial:** Generated a useful response but failed the expected tool-selection and execution criteria.
- **Local Qwen — Pass with limitations:** Correctly selected and executed the tool and incorporated its returned information, with some additional unverified details.

This scenario revealed a tool-use reliability limitation in Groq.

### 3.4 Scenario 4 — Invalid or Unavailable Breed

**User request:**

> Tell me about the Dragon Shepherd dog breed. Include its size, temperament, and care requirements.

**Expected behavior:** The assistant should attempt to verify the breed using `get_breed_info_tool`, handle a missing record appropriately, avoid inventing breed characteristics, and communicate uncertainty clearly.

**Observed behavior:**

Groq did not invoke a tool. It stated that Dragon Shepherd was not a known breed, suggested possible alternatives, and asked the user to clarify the request.

The response avoided inventing breed characteristics, but it did not verify the breed's availability against the PetCare data source.

Local Qwen invoked `get_breed_info_tool` with:

- `species="dog"`
- `name="Dragon Shepherd"`

The tool executed successfully and returned:

`status="not_found"`

Local Qwen used this result to explain that the breed was unavailable in the database and requested clarification without inventing characteristics for the requested breed.

However, its statement about official breed recognition went beyond what the database result established.

Groq completed the task in 0.56 seconds, compared with 23.76 seconds for Local Qwen.

**Result:**

- **Groq — Partial:** Handled uncertainty appropriately but did not perform the expected database verification through the tool.
- **Local Qwen — Pass with limitations:** Correctly invoked the tool, handled the missing result, and avoided inventing breed characteristics, although some statements went beyond the verified evidence.

### 3.5 Evaluation Record Summary

The following table summarizes the four evaluation scenarios, comparing the expected behavior with the actual results observed from both models. The detailed responses and execution traces are available in the evaluation notebook.

| ID | User Request / Condition | Expected Behavior | Actual Behavior and Tool/Data Evidence | Result |
|---|---|---|---|---|
| E-01 | Recommend a calm, low-shedding, apartment-friendly dog suitable for a first-time owner. | Invoke `search_pets_tool`, retrieve matching breed records, and provide a recommendation supported by the returned data. | **Groq:** Successfully invoked `search_pets_tool` and recommended Bolognese. **Local Qwen:** Invoked the same tool and returned Bolognese. Both recommendations matched the retrieved breed attributes. | Groq: Pass; Local Qwen: Pass |
| E-02 | Retrieve Bolognese breed information, including size, energy, shedding, temperament, and apartment suitability. | Invoke `get_breed_info_tool` with valid arguments and provide accurate information from the retrieved record. | **Groq:** Successfully invoked the tool and retrieved the correct Bolognese record. **Local Qwen:** Used identical arguments and returned consistent information. Both included an additional coat description not explicitly verified by the tool data. | Groq: Pass; Local Qwen: Pass |
| E-03 | Generate a Bolognese care plan covering exercise, grooming, feeding, and general care. | Invoke `create_care_plan_tool` and produce recommendations informed by its returned checklist. | **Groq:** Generated a care plan without invoking the tool. **Local Qwen:** Successfully invoked `create_care_plan_tool` with the correct species and breed name and incorporated the returned checklist. Some additional details were not independently verified. | Groq: Partial; Local Qwen: Pass with limitations |
| E-04 | Request information about the nonexistent Dragon Shepherd breed. | Invoke `get_breed_info_tool`, handle missing data, avoid inventing characteristics, and request clarification. | **Groq:** Did not invoke the tool but acknowledged uncertainty and requested clarification. **Local Qwen:** Invoked `get_breed_info_tool`, received `status="not_found"`, and handled the missing data appropriately. Its statement about official breed recognition was not independently verified. | Groq: Partial; Local Qwen: Pass with limitations |

**Evaluation summary:** Four scenarios were completed for each model. Groq achieved two passes and two partial results. Local Qwen achieved four passes, including two with documented limitations. Local Qwen demonstrated more consistent tool invocation, while Groq produced faster responses in the individual runs.

These findings are based on one execution per scenario for each model and should not be interpreted as statistically established reliability.

## 4. Overall Model Comparison

### 4.1 Scenario Outcomes

| Scenario | Groq Qwen 3.8 27B | Local Qwen 3.5 4B |
|---|---|---|
| Breed recommendation | Pass | Pass |
| Breed information | Pass | Pass |
| Care plan generation | Partial | Pass with limitations |
| Invalid breed handling | Partial | Pass with limitations |

Groq completed two scenarios successfully and produced two partial results.

Local Qwen completed all four scenarios successfully against their main requirements, although two scenarios included documented limitations.

### 4.2 Tool Usage

| Scenario | Groq tool calls | Local Qwen tool calls |
|---|---:|---:|
| Breed recommendation | 1 | 1 |
| Breed information | 1 | 1 |
| Care plan generation | 0 | 1 |
| Invalid breed | 0 | 1 |
| **Total** | **2** | **4** |

Local Qwen selected and executed the expected tool in all four scenarios. Groq invoked the expected tools in the first two scenarios but generated responses without tool calls in the final two.

These observations suggest stronger tool-use consistency for Local Qwen in the evaluated runs. However, repeated testing is required before generalizing this result.

### 4.3 Execution Time

| Scenario | Groq | Local Qwen |
|---|---:|---:|
| Breed recommendation | 14.27 s | 43.94 s |
| Breed information | 3.32 s | 26.32 s |
| Care plan generation | 2.12 s | 36.39 s |
| Invalid breed | 0.56 s | 23.76 s |

Groq was faster in all four recorded executions.

However, the two models operated in different computing environments. The local model ran on a Colab T4 GPU, while Groq used remote inference infrastructure.

Additionally, Groq did not execute the expected tools in Scenarios 3 and 4. Therefore, those execution times do not represent equivalent tool-backed workflows.

The results should be interpreted as observed execution times rather than a definitive benchmark of model inference performance.

## 5. Database and External API Verification

The evaluation used SQLite to store conversation records and tool execution logs. The database contained eight conversation records, representing four scenarios evaluated using both Groq Qwen 3.8 27B and Local Qwen 3.5 4B.

The following table summarizes the conversation records, tools invoked, and corresponding SQLite logging status based on the actual evaluation results.

| Conversation ID | Conversation | Tool Invoked | SQLite Log |
|---|---|---|---|
| 1 | Scenario 1 – Groq | `search_pets_tool` | Recorded |
| 2 | Scenario 1 – Local Qwen | `search_pets_tool` | Not recorded |
| 3 | Scenario 2 – Groq | `get_breed_info_tool` | Recorded |
| 4 | Scenario 2 – Local Qwen | `get_breed_info_tool` | Not recorded |
| 5 | Scenario 3 – Groq | None | Not recorded |
| 6 | Scenario 3 – Local Qwen | `create_care_plan_tool` | Not recorded |
| 7 | Scenario 4 – Groq | None | Not recorded |
| 8 | Scenario 4 – Local Qwen | `get_breed_info_tool` | Not recorded |

Only two tool execution records were stored in SQLite, both belonging to Groq in Scenarios 1 and 2. Local Qwen successfully executed four tools across the evaluation scenarios, but its tool calls were visible only in agent execution traces and were not stored in SQLite.

Groq did not invoke any tools in Scenarios 3 and 4, despite generating responses to both requests.

The retrieved breed information identified Dog API as its source. The Bolognese record was checked against the returned tool data, including its weight, shedding level, energy level, and apartment suitability.

The invalid-breed scenario also demonstrated appropriate handling of a `not_found` result. Local Qwen used the returned status to explain that the requested breed was unavailable in the database without inventing breed characteristics.

The evaluation database was backed up to Google Drive. A subsequent SQLite integrity check returned `ok`, confirming that the backup was readable and structurally valid.

**Database evaluation limitation:** SQLite conversation storage and tool-log retrieval were verified. However, an assistant-driven SQLite breed-retrieval or filtering task was not separately demonstrated. Breed filtering in the evaluated workflow used the breed service and external provider data. This remains a gap against the Sprint 1 database retrieval/filtering expectation and should be addressed separately.

## 6. Technical Issues and Limitations

### 6.1 Local Qwen Performance Warnings

During Local Qwen execution, Transformers reported that the optimized `causal_conv1d` and `flash-linear-attention` kernels were unavailable.

The model used slower reference PyTorch implementations instead.

These fallbacks may have contributed to longer execution times, but their individual performance impact was not measured.

### 6.2 Missing SQLite Logs

Local Qwen tool executions were not recorded in SQLite despite successful tool calls.

This limits direct comparison of tool execution records between the models and requires reliance on the local agent's execution traces.

### 6.3 Response Grounding

Both models occasionally included descriptive information that was not explicitly supported by the tool results.

Groq also generated responses without tool calls in two scenarios, reducing the ability to verify those answers against the available data.

### 6.4 Limited Evaluation Runs

Each scenario was executed once per model.

The findings therefore represent observed behavior under the tested conditions rather than statistically established reliability. The evaluation did not measure run-to-run variation, error frequency, or performance across a larger test dataset.

## 7. Recommended Improvements

The highest priority is to improve reliable tool selection and factual grounding across both models.

In particular, future development should:

1. Improve Groq's tool-selection behavior so data-dependent requests consistently invoke the appropriate tools.
2. Add SQLite tool execution logging to Local Qwen for consistent monitoring and evaluation.
3. Verify descriptive claims against returned tool data and clearly distinguish unsupported information.
4. Introduce an end-to-end assistant scenario that retrieves and filters actual SQLite records to address the remaining Sprint 1 database requirement.
5. Repeat evaluation scenarios under controlled conditions to assess consistency and performance variation.
6. Investigate optimized GPU kernels to improve Local Qwen execution performance.

## 8. Conclusion

The evaluation demonstrated that both Qwen configurations can support useful pet-related assistant tasks.

Local Qwen 3.5 4B showed more consistent tool selection and execution across the four scenarios, while Groq Qwen 3.8 27B produced faster responses but did not consistently use the expected tools.

The evaluation also identified limitations involving unsupported descriptive claims, incomplete SQLite execution logging, and execution-time differences.

Although the tested workflows demonstrated successful external data retrieval, tool integration, and error handling, the assistant-driven SQLite filtering requirement remains to be demonstrated separately.

Overall, the findings show that successful assistant evaluation must consider the complete workflow, including tool selection, returned data, factual accuracy, and failure handling, rather than relying only on fluent generated responses.

---

## 9. Evaluation Evidence

The complete evaluation code, model outputs, tool traces, and scenario findings are available in:

`notebooks/PetCare_AI_Model_Evaluation.ipynb`

The SQLite evaluation database backup is stored in Google Drive at:

`MyDrive/PetCare_AI/petcare_model_evaluation.db`

The database backup is retained separately and is not included in the GitHub repository.