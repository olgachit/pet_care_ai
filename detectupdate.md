# Development updates

## 1. Make breed searches match available API data

### First intuition

**Previously:** You ask, “Find a low-shedding cat.” The API has no Cat shedding ratings, so our tool returns no results—even though suitable cats might exist.

**Now:** The tool explains, “Cat shedding data is unavailable. We can search by weight or temperament instead.” A search for both cats and dogs can return verified Dog matches while explaining that Cats could not be checked against that requirement.

**Benefit:** Missing information no longer looks like proof that no suitable breed exists. Both-species searches also stop failing because of inconsistent species values.

### What changed and why

- Kept the Cat mapper unchanged. Your fresh notebook inspection found no tested trait ratings in any of 107 Cat records. Temperament was present in all 107. The first 20 Dog records supplied the tested traits; this does not establish coverage of every Dog page.
- Added `BreedService.search_breeds_report()`. It accepts `cat`, `dog`, or `both`; `any` is an alias for `both`. Existing single-species `search_breeds()` still returns a list.
- Unsupported Cat filters (`energy_level`, `max_shedding`, `apartment_friendly`, and enabled `hypoallergenic`) produce an explicit limitation before an API fetch. Weight and temperament searches still work. Unknown traits remain `None`; no ratings are invented.
- Changed the search tool's default from invalid `any` to `both`. Its output is now a report dictionary rather than a bare list. Its shared tool description tells both agent implementations how to explain limitations without silently dropping requirements.
- Reserved 10 result slots per species for combined searches, or 20 for a single species. Counts describe all matching records before truncation. This is a size limit, not suitability ranking.

### Connected files

| File | Role |
|---|---|
| `src/services/breed_service.py` | Reject unsupported Cat filters; combine species and report limitations |
| `src/tools/breed_tools.py` | Publish tool guidance and serialize the report for the agent |
| `tests/test_breed_search.py` | Check missing-data handling, valid filters, species aliases, limits, and tool output |
| `src/agents/groq_agent.py`, `src/agents/qwen_local_tools.py` | Existing consumers: serialize arbitrary tool results and read shared descriptions; no edits needed |

```mermaid
flowchart TD
    A[Search request] --> B{Requested species}
    B --> C[Cat: check supported filters]
    B --> D[Dog: apply existing filters]
    C -->|Unsupported criterion| E[Explicit limitation; no Cat fetch]
    C -->|Weight / temperament| F[Fetch and filter Cats]
    D --> G[Search report]
    E --> G
    F --> G
    G --> H[Agent explains verified matches and unavailable information]
```

### Reading the result

- `success`: supported search produced matches.
- `no_matches`: supported search produced no matches.
- `unsupported_filters`: Cat-only search could not evaluate the requested ratings.
- `partial`: combined search could evaluate Dogs but not Cats. Check `match_counts`: Dogs may also have zero matches.
- `breeds`: verified candidates only; unavailable criteria are never silently ignored.
- `limitations`: species, unsupported filter names, and explanation.
- `truncated`: more matches exist than the returned size limit.

Actual API exceptions still become tool errors rather than “no matches.” Specific breed lookups and care plans still require one species. Agent wording is guided by the tool description, not guaranteed by a deterministic UI message.

### Verification and notebook checks

Automated command: `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py'`. Result: **76 tests passed**, including 12 new search tests. Live API and hosted-model tests were not run for this change.

After restarting your notebook kernel and running the existing project-path setup, this check needs no network or API key:

```python
from src.tools.breed_tools import search_pets_tool

result = search_pets_tool.invoke({"species": "cat", "max_shedding": 2})
assert result["status"] == "unsupported_filters"
assert result["breeds"] == []
print(result["limitations"][0]["message"])
```

Optional live check (requires your Cat API key):

```python
result = search_pets_tool.invoke({"species": "cat", "max_weight_kg": 6})
assert result["status"] in ("success", "no_matches")
assert not result["limitations"]
assert all(b["weight_max_kg"] <= 6 for b in result["breeds"])
print(result["status"], result["match_counts"])
print([b["name"] for b in result["breeds"]])
```

This step improves correctness. Breed-data caching and its speed measurements belong to the next approved step. The personal `test.ipynb` and your existing normalizer deletion are not part of this change.
