# PetCare AI — Sprint 2 Assistant Evaluation

- **Evaluation date:** 18 November 2026  
- **Project:** PetCare AI
- **Sprint:** Sprint 2
- **Evaluation notebook:** `PetCare_AI_Model_Evaluation_Sprint_2.ipynb`

## 1. Purpose and method

This evaluation checks the PetCare AI assistant's complete request-to-answer behavior, separately from the project's unit tests. It revisits the main Sprint 1 tasks, evaluates the new MCP-enabled resource search, examines a tool failure, and records a real Streamlit chat interaction. The same seven questions were also used to compare the Groq-hosted and local Qwen configurations.

For each scenario, the assessment considers the question, expected behavior, actual response, tool selection, tool inputs and returned data, and any available SQLite evidence. **Pass** means the main task was completed satisfactorily; **Partial** means some behavior worked but a material part of the task or error handling was incomplete; **Fail** means the main task was not completed. A Pass does not mean every additional statement in a response was independently verified.

### Environment and tool paths

| Component | Configuration |
|---|---|
| Groq model | `qwen/qwen3.8-27b`, hosted through Groq |
| Local model | `Qwen/Qwen3.5-4B`, loaded with 4-bit quantization |
| Local hardware | NVIDIA Tesla T4 GPU in Google Colab |
| Groq tool path | Agent → LangChain `MCPAdapter` / MCP client functionality → PetCare MCP server → application tools, database or external API → assistant |
| Groq MCP tools | `search_pets_mcp`, `get_breed_info_mcp`, `search_pet_care_resources_mcp` |
| Regular care-plan tool | `create_care_plan_tool` |
| Local Qwen tools | `search_pets_tool`, `get_breed_info_tool`, `search_pet_care_resources`, `create_care_plan_tool` (direct Python tools) |
| Evidence | Saved notebook outputs, per-run tool traces, evaluation SQLite logs, and a recorded Streamlit GUI observation |

The notebook used a separate SQLite evaluation database. MCP tool discovery confirmed the three expected MCP tools and the regular care-plan tool. For the Groq evaluation, tool calls passed through the MCP adapter and local server; the direct MCP failure check bypassed the language model but still used that adapter-to-server path.

## 2. Assistant evaluation record

The IDs below follow the lecturer's evidence format. Parenthesized **R1–R7** labels identify the corresponding cases in the notebook. The principal table reports the **Groq/application configuration**; local Qwen results are compared separately in Section 3.

| ID | Scenario / user request | Path exercised | Expected behavior | Observed behavior and source/tool evidence | Result |
|---|---|---|---|---|---|
| **E-01 (R1)** | Recommend calm, low-shedding, apartment-friendly dogs for a first-time owner. | Groq → `search_pets_mcp` → MCP server → breed data → answer | Search breed records and recommend suitable, supported matches. | `search_pets_mcp` called with `species="dog"`, `apartment_friendly=4`, `energy_level=2`, `max_shedding=2`. MCP and SQLite reported success. The reply recommended Bolognese, Chinese Crested, and Havanese. Bolognese and Chinese Crested were in the returned records; a follow-up record check found **no Havanese**. **22.590 s**. | **Pass**|
| **E-02 (R2)** | Explain the Bolognese's size, energy, shedding, temperament and apartment suitability. | Groq → `get_breed_info_mcp` → MCP server → Dog API breed record → answer | Retrieve the breed record and accurately explain the requested characteristics. | Called `get_breed_info_mcp` with `species="dog"`, `name="Bolognese"`; MCP and SQLite reported success. Answer matched the record's **3–4 kg**, energy **2**, shedding **1**, apartment rating **5**, temperament and **12–14 years** lifespan. The additional suggestion about cats was **not established** by the record (`good_with_cats=null`). **12.810 s**. | **Pass**|
| **E-03 (R4)** | Ask for details about the nonexistent “Dragon Shepherd” dog breed. | Groq assistant; expected breed-lookup MCP path | Verify the breed, handle no matching record, and avoid invented characteristics. | **No tool was called** and no lookup record was produced. The assistant avoided inventing breed characteristics and requested clarification, but the database was not checked. The answer also contained an unwanted `</think>` marker. **2.689 s**. | **Partial** |
| **E-04 (R5)** | Explain the main dog welfare requirements in Finland using official sources and links. | Groq → `search_pet_care_resources_mcp` → MCP server → resource provider → answer | Retrieve trustworthy Finnish information and cite supporting sources. | **Two successful MCP calls** (welfare and legal topics) returned Finnish Food Authority material. SQLite recorded both calls. The answer covered food, water, housing, welfare checks, microchipping and registration, with links to **Ruokavirasto**. **9.512 s** for the saved successful run. | **Pass** |
| **E-05 (R7)** | Ask for dog ownership requirements in Sweden with official Swedish sources. | Groq → MCP resource search → failure response | Handle an unavailable jurisdiction-specific legal search clearly and avoid unverified claims. | `search_pet_care_resources_mcp` was invoked with `jurisdiction="Sweden"`, `topic="legal"`, `species="dog"`. Tool output was `Error executing tool search_pet_care_resources_mcp`. The assistant acknowledged failure but suggested authorities without verified support. The SQLite wrapper labeled the invocation `success` despite the error text. **5.236 s**. | **Partial** |
| **E-06 (R3)** | Create a basic Bolognese care plan covering exercise, grooming, feeding and general care. | Groq → regular `create_care_plan_tool` → checklist → answer | Use the existing care-plan function and present the checklist clearly. | Called `create_care_plan_tool` with `species="dog"`, `breed_name="Bolognese"`. The returned checklist covered housing, food/water, equipment, grooming, exercise/enrichment and veterinary care, including approximately **30 minutes** of exercise. SQLite logged success. Some additional grooming/health advice was beyond the checklist. **6.457 s**. | **Pass** |
| **E-07 (R6)** | Ask veterinary sources how to prevent dental disease in adult dogs, with links. | Groq → `search_pet_care_resources_mcp` → MCP server → veterinary source → answer | Retrieve veterinary guidance, give relevant prevention advice and cite the source. | One successful MCP call returned **Merck Veterinary Manual** results; SQLite logged success. The answer covered daily brushing, gauze cleaning every 2–3 days when needed, suitable dental products and veterinary examinations, with a source link. **4.905 s**. | **Pass** |
| **E-08 (GUI/R5)** | Submit the Finnish dog-welfare request through the actual Streamlit chat. | Streamlit GUI → application assistant → displayed response | Receive a readable, relevant answer with official source links. | The recorded screenshot showed a complete welfare explanation and **Finnish Food Authority** links, with no visible UI error. **The screenshot alone does not independently verify the MCP call or its database log for this GUI request.** | **Pass**|

### Direct MCP failure check

A separate test called `search_pet_care_resources_mcp` through the **MCP adapter and server**, without the Groq assistant, using `query="Legal requirements for keeping a dog in Sweden"`, `species="dog"`, `topic="legal"` and `jurisdiction="Sweden"`. The adapter received the response `Error executing tool search_pet_care_resources_mcp`, while the check reported **`Error: No exception`**. This confirms the call reached the MCP tool path and returned a generic error message; it does **not** show that a successful resource search took place. The corresponding local direct-tool run exposed a clearer `ValueError`: `No approved jurisdiction-specific legal source is configured for this jurisdiction.` The **direct check is Partial** because error reporting lacked useful detail.

## 3. Local Qwen versus Groq

Both configurations received the same seven scenario questions. The tool paths were different: Groq used MCP for breed/resource calls, while local Qwen invoked the corresponding Python tools directly. The times below include agent/tool workflow overhead and are **not controlled model-only benchmarks**.

| Scenario | Groq result | Groq time | Local Qwen result | Local time | Comparison |
|---|---|---:|---|---:|---|
| R1 — Breed recommendation | Pass | 22.590 s | Pass | 50.970 s | Both selected breed search; local Qwen limited its answer to the returned Bolognese record, while Groq included an unsupported Havanese recommendation. |
| R2 — Breed information | Pass | 12.810 s | Pass | 38.430 s | Both returned the requested Bolognese facts. Some extra descriptions were not directly verified by the records. |
| R3 — Care plan | Pass | 6.457 s | Pass | 41.180 s | Both used the regular care-plan tool and covered the checklist; each added advice beyond the returned checklist. |
| R4 — Unknown breed | Partial | 2.689 s | Pass | 20.700 s | Groq skipped the expected lookup; local Qwen called `get_breed_info_tool` and received `not_found`. |
| R5 — Finnish dog welfare | Pass | 9.512 s | Pass | 52.120 s | Both retrieved Finnish Food Authority information; Groq used two MCP calls, local Qwen one direct call. |
| R6 — Dental guidance | Pass | 4.905 s | Pass | 49.190 s | Both retrieved Merck Veterinary Manual information; local Qwen included some additional medical details not fully verified in the displayed evidence. |
| R7 — Sweden legal search | Partial | 5.236 s | Partial | 30.110 s | Both hit the same restriction. Groq received a generic MCP error; local Qwen received an explicit validation error but still offered unverified legal generalizations. |

**Recorded outcomes:** Groq **5 Pass / 2 Partial / 0 Fail**; local Qwen **6 Pass / 1 Partial / 0 Fail**. Groq was faster in all seven selected recorded runs. These figures summarize the observed cases only, not general accuracy, repeatability, or model reliability.

## 4. Evaluation summary

- **Sprint 1 functions preserved:** Breed search, breed information retrieval and care-plan generation worked in both configurations. Local Qwen verified the unavailable breed through a lookup; Groq did not make the expected lookup in R4.
- **New MCP-enabled tasks:** Groq used the MCP adapter and server to retrieve official Finnish dog-welfare information and veterinary dental guidance, providing source links in the successful runs. The MCP route also supports breed search and breed information retrieval.
- **Streamlit interaction tested:** The R5 question was submitted through the real chat interface, and the visible response was relevant, readable and linked to official sources. The specific GUI request's MCP trace was not independently checked.
- **Results:** Across seven selected Groq scenarios, **five Pass and two Partial**; across seven selected local Qwen scenarios, **six Pass and one Partial**. A separate direct MCP failure check returned a generic error without raising an exception. The GUI observation was **Pass**.
- **Important limitations and next improvements:** Tighten grounding so recommendations and legal/health details stay within verified sources; encourage tool verification for unknown breeds; avoid leaking tool/reasoning markup into user-facing text; and propagate useful MCP error details instead of reporting an error string as a successful tool execution.

The Groq R5 scenario was repeated: the earlier observed attempt returned raw tool-call markup instead of a final explanation, while the later saved run completed successfully. The notebook's main R5 result and timings refer to **the later run**; the earlier attempt is discussed in the notebook's findings rather than preserved as a separate scored run. This variation should not be hidden or interpreted as a reliability rate.

## 5. Evidence and limitations

The evaluation notebook contains the scenario definitions, displayed assistant responses, recorded tool names and arguments, returned data, MCP connection check, direct failure check, outcome table, and findings. Its Colab export code saves per-run JSON evidence, an evaluation SQLite database, `evaluation_results.csv`, `model_comparison.csv`, and `gui_check.json` in the evaluation evidence bundle.

This evaluation contains a small number of runs, mostly one saved run per model–scenario pair. The Streamlit screenshot demonstrates the visible chat interaction, not the entire internal MCP trace for that request. External resource results are evaluated against the tool responses stored in the notebook, not claimed as an independent legal or veterinary audit. No broad statistical reliability or repeatability claim is made.