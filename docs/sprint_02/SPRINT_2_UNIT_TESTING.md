# Unit Test Evidence

## Summary

- **Total tests executed:** 254 tests, with 24 additional subtests
- **Passed:** 254
- **Failed:** 0
- **Skipped:** 0
- **Code coverage:** 72% across `src/` and `app/`
- **Main areas successfully tested:** authentication, database services, breed providers and mappers, MCP session handling and server tools, Tavily resource requests, care-plan services, user context, Streamlit UI pages, and food-calculator calorie and portion calculations

The suite completed without test failures. Tavily and several MCP adapter paths are unit-tested with mocks. `test_petcare_mcp_connection()` uses a real local MCP client-server session, but does not call an external live API.

## Test Execution

The complete test suite was executed from the project root with:

```text
python -m pytest -q --cov=src --cov=app --cov-report=term-missing
```

No project-specific `pytest.ini`, `pyproject.toml`, `setup.cfg`, or `.coveragerc` file is configured. The command uses the installed pytest coverage plugin and reports coverage for both the `src` and `app` directories.

## Unit Test Evidence Table

| Function/component | Test input or condition | Expected result | Actual result | Status |
|---|---|---|---|---|
| Database: conversation and message operations | Create a conversation, save user/assistant messages, and save a successful tool execution | Records are persisted and associated with the conversation | Executed database tests passed and confirmed the recorded rows | Pass |
| Database: owner access, rename, and delete | Conversation owned by one user; rename/delete attempted with matching and non-matching owner IDs | Owner can rename/delete; unauthorized access is rejected | Executed database tests passed for rename, delete, owner access, guest transfer, and guest deletion | Pass |
| Database: duplicate and invalid records | Duplicate email/username, pet species `rabbit`, invalid recommendation values | SQLite integrity or validation errors are raised | Integrity tests passed and rejected duplicate email/username, invalid pet species, duplicate profiles, and invalid values | Pass |
| Authentication: login | Correct credentials, wrong password, and unknown email | Correct credentials return a user ID; wrong credentials return `None` | Login tests passed with the corresponding integer ID or `None` result | Pass |
| Authentication: password handling | `PetCare123!` hashed and then verified; wrong password checked | Stored value differs from plaintext and verification works only for the correct password | Password tests passed; the stored hash was verified successfully and mismatches were rejected | Pass |
| User registration and management | Valid registration, duplicate email/username, invalid email, weak password, mismatch, missing age confirmation, and blank username | Valid users are created; invalid/duplicate inputs raise `ValueError` or preserve no username | Registration tests passed for success, duplicate and validation cases, password hashing, normalization, and blank-username handling | Pass |
| Authentication session | Valid, revoked, and expired session tokens | Valid session survives lookup; revoked and expired sessions are rejected | Session tests passed for lookup, revoked token rejection, and expired token rejection | Pass |
| Breed search and filtering | Filter Small Dog and Large Dog by weight, energy, shedding, apartment friendliness, hypoallergenic, and temperament | Only `Small Dog` is returned when every filter matches | Service test passed and returned `["Small Dog"]` | Pass |
| Breed search empty and boundary cases | Cat search with `max_weight_kg=2`, no matching cat breeds | Status `no_matches` and an empty breed set | Empty-search test passed with `status="no_matches"` | Pass |
| Breed search invalid/error cases | Species `bird`, weight `-1`, shedding `6`, or dog provider `RuntimeError("upstream down")` | Invalid inputs raise `ValueError`; provider failures propagate `RuntimeError` | Test suite passed and observed the specified validation and provider-error behavior | Pass |
| Breed API client and pagination | Dog list request with `limit=10`, `page=2`; Labrador search following a next-page URL | First result is returned; search follows both pages and returns the target ID `target` | Dog API tests passed for valid data, two-page pagination, invalid pagination, and HTTP failure propagation | Pass |
| Cat API client and mapping | Environment key `test-key`, valid `[{"id":"bengal","name":"Bengal"}]`, missing key, and record missing `name` | Valid cat is mapped; missing key or invalid fields raise `ValueError` | Cat API tests passed for valid, missing-key, and invalid-response cases | Pass |
| Breed data mapping | Dog and cat raw API records; missing or invalid weight ranges | Valid fields are normalized and missing/invalid ranges do not produce invalid weight values | Mapping tests passed for normalization, required-field rejection, lifespan parsing, and weight parsing | Pass |
| Care-plan generation | General `cat` and `dog`; invalid species `rabbit`; `CAT ` normalization | Species is normalized, cat/dog equipment differs, and rabbit is rejected | Care-plan tests passed for general cat/dog plans, normalization, invalid species, unknown breed, and blank breed name | Pass |
| Care-plan breed enrichment | Mock breed `Golden Retriever` with 60 exercise minutes; unknown cat breed | Known breed adds status and breed checklist details; unknown breed keeps general checklist | Both breed-enrichment paths passed as implemented in the executed tests | Pass |
| MCP server metadata and delegation | Expected MCP metadata; dog search with `max_shedding=2`; Beagle lookup; vaccination resource search | Server metadata is correct and MCP functions delegate with the supplied arguments | MCP server tests passed for metadata and all three delegation functions | Pass |
| MCP real local client-server connection | Start the local PetCare MCP server, discover its tools, and convert the discovered tools to Groq schemas | Local server session opens and all expected tools are available | `test_petcare_mcp_connection()` passed and established a real local MCP session without an external API call | Pass |
| MCP client session discovery | Mock adapter returns `search_pets_mcp`, `get_breed_info_mcp`, and `search_pet_care_resources_mcp` | Session yields the adapter and a tool map containing all expected names | Discovery test passed and awaited `list_tools()` once | Pass |
| MCP missing server file | Server path reported as not present | `FileNotFoundError` with the missing-server path | Missing-server test passed and raised `FileNotFoundError` | Pass |
| MCP missing tools | Adapter returned only `search_pets_mcp` and `get_breed_info_mcp` | `RuntimeError` reports `search_pet_care_resources_mcp` missing | Missing-tool test passed and raised the expected `RuntimeError` | Pass |
| MCP adapter failures | Mock adapter raised `RuntimeError("adapter failed")` or `OSError("cannot start server")` | Original exception type and message are propagated | Both adapter-failure cases passed | Pass |
| MCP client tool execution | Groq requests `get_breed_info_mcp` with `{"species":"dog","name":"Golden Retriever"}` | MCP tool result is used and a final answer is returned | Mocked tool-execution integration test passed with one tool call and a final answer | Pass |
| Tavily valid search | Query `"  Puppy vaccine schedule  "`, domain `ruokavirasto.fi`, `max_results=3` | Query is trimmed and Tavily receives restricted-domain basic search parameters | Mocked Tavily client received the exact expected arguments and returned `"Puppy vaccines"` | Pass |
| Tavily validation boundaries | Empty/whitespace/`None` query; empty or blank domains; limits `True`, `False`, `0`, `6`, `1.5`, `"3"`, or `None` | Invalid inputs raise `ValueError` | All invalid Tavily input parameterizations passed and raised `ValueError` | Pass |
| Tavily API and key errors | Mocked search raised `RuntimeError("Tavily unavailable")`; API key removed | API error and missing-key configuration are raised | API-error and missing-key tests passed | Pass |
| Tool argument validation | Unknown tool, missing arguments, invalid arguments, or repeated/invalid agent calls | Invalid calls are rejected or stopped without inventing a result | Tool-failure and local-tool tests passed for unknown tools, missing arguments, malformed XML, invalid arguments, and repeated calls | Pass |
| Food calculator normal calculations | Dog 10 kg adult moderate; cat 4 kg adult moderate; puppy/kitten, senior, low/high activity | Correct RER, calories, dry-food grams, cups, and two-meal portions | Calculated output tests passed for all parameter combinations, including dog 630 kcal/175 g and cat 238 kcal/60 g examples | Pass |
| Food calculator missing input | `None`, `0`, `""`, or `False` weight | Empty-result guidance asks the user to enter/pick a weight | All missing/empty-weight tests passed and rendered the expected guidance | Pass |
| Food calculator invalid weight | `"not-a-number"` or `-2` | Invalid numeric input raises `ValueError` or `TypeError` instead of a recommendation | Both invalid-weight tests passed | Pass |
| Streamlit page/business logic | Home and food-calculator page execution; food-calculator form and result rendering | Pages render without exceptions and show their headings/calculation UI | Streamlit tests passed for Home, Find Pet, and food-calculator page definitions | Pass |

## Limitations

- Coverage is partial rather than complete across the application.
- User interface behavior that requires browser interaction or real external services was validated through Streamlit tests or mocked components where direct unit testing was practical.
- Tavily and mocked MCP unit tests avoid live API calls and keep the suite deterministic. The local MCP connection test starts the repository's local MCP server and validates local client-server discovery.
- The report does not include assistant-level or end-to-end AI evaluation results.