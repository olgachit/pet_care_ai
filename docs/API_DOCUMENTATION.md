# PetCare AI — API Documentation

## Overview

PetCare AI retrieves cat and dog breed information from two external APIs:

- **The Cat API** — cat breed data
- **Dog API** — dog breed data

The application uses these API wrappers to retrieve breed records and search for breeds. Responses are validated before being returned to the application.

## Configuration

### The Cat API

The Cat API requires an API key.

Add the key to a `.env` file:

```env
CAT_API_KEY=your_api_key_here
```

The application loads the key using `python-dotenv`. In Google Colab, the key can alternatively be stored in Colab Secrets under `CAT_API_KEY`.

If the key is missing, `get_cat_api_key()` raises a ValueError.

### Dog API
The Dog API wrapper does not require an API key in the current implementation.
### Cat API
Base URL: `https://api.thecatapi.com/v1`

Requests include the API key in the `x-api-key` header and use a 20-second timeout.

#### Get all cat breeds

Endpoint: `GET /breeds`
Wrapper function: `get_cat_breeds()`

Returns a list of cat breed records. The response is validated to ensure it is a list and each breed is a dictionary containing `id` and `name`.

Successful return: `list[dict]`

#### Search cat breeds

Endpoint: `GET /breeds/search`
Wrapper function: `search_cat_breeds(name: str)`

Parameter | Location | Required | Description
|---------|----------|----------|-----------|
|    q	  | Query string | Yes | Breed name or search text |

The function rejects an empty or non-string breed name with `ValueError`.

Successful return: `list[dict]`

The returned list may contain zero, one, or multiple matching breed records.

### Dog API
Base URL: `https://dogapi.dog/api/v2`

Requests use a 20-second timeout. The wrapper requests paginated breed data.

#### Get a page of dog breeds

Endpoint: `GET /breeds`
Wrapper function: `get_dog_breeds(limit: int = 5, page: int = 1)`

Parameter | Location | Default | Description
|---------|----------|----------|-----------|
page[size] | Query string | 5 | Maximum number of breeds requested per page
page[number] | Query string | 1 | Page number, starting at 1

Both parameters must be positive integers. Boolean values are rejected.

Successful return: `dict`

The response must contain a `data` field whose value is a list. The function returns the complete API response, including any pagination metadata.

#### Search for an exact dog breed name

Endpoint: `GET /breeds`
Wrapper function: `search_dog_breed(breed_name: str)`

The function requests breed records in pages of 100 and follows the API’s `links.next` pagination link until it finds an exact, case-insensitive match or reaches the end.

Parameter | Location | Required | Description
|---------|----------|----------|-----------|
breed_name | Function argument | Yes | Breed name to match

The function rejects an empty or non-string breed name with `ValueError`.

Successful return: `dict | None`

Returns the matching breed record, or None if no exact match is found.

## Error handling

The wrappers use `requests.get()` and call `raise_for_status()`. HTTP errors are therefore raised by the Requests library.

Additional validation errors include:
- Cat API response is not a list.
- A cat breed record is not a dictionary or is missing id or name.
- Dog API response does not contain a list in data.
- Invalid or empty breed search input.
- Missing Cat API key.

Network errors and request timeouts may also be raised by Requests.

## Notes and limitations

- The Cat API and Dog API return different response structures.
- The application should normalize the returned records before using them together.
- Normalization creates a consistent internal structure, but it cannot supply fields that an API does not provide.
- The amount of available breed information may differ between dogs and cats.
- Breed information and recommendations are intended as general guidance, not veterinary advice.
Dependencies
requests
python-dotenv

## Dependencies

```env
requests
python-dotenv
```