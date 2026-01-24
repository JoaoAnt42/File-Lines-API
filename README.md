# File Lines API

A Flask web service for uploading text files and retrieving random or longest lines with content negotiation support.

## Features

- **Interactive Homepage** — Browse the API documentation and upload files directly from your browser at `/`
- **File Upload** — Upload and store text files via the web interface or API
- **Random Line** — Get a random line from any uploaded file
- **Random Line Backwards** — Get a random line reversed
- **Longest 100 Lines** — Get the 100 longest lines across all files
- **Longest 20 Lines (Single File)** — Get the 20 longest lines from the latest file
- **Content Negotiation** — Random line endpoints support `text/plain`, `application/json`, and `application/xml`

## Setup

```bash
uv venv && uv pip install -e ".[dev]"
source .venv/bin/activate
python run.py
```

Visit http://127.0.0.1:5000 for the interactive homepage.

## Test

```bash
uv run pytest
```

## Endpoints

| Method | Endpoint                        | Description                           |
| ------ | ------------------------------- | ------------------------------------- |
| GET    | `/`                             | Interactive homepage with upload form |
| GET    | `/health`                       | Health check                          |
| POST   | `/api/v1/upload`                | Upload text file (form field: `file`) |
| GET    | `/api/v1/random-line`           | Random line from any file             |
| GET    | `/api/v1/random-line-backwards` | Random line reversed                  |
| GET    | `/api/v1/longest-lines`         | 100 longest lines (all files)         |
| GET    | `/api/v1/longest-lines-single`  | 20 longest lines (latest file)        |

## Content Negotiation

`/api/v1/random-line` and `/api/v1/random-line-backwards` support multiple response formats based on the `Accept` header:

| Accept Header       | Response Format                                          |
| ------------------- | -------------------------------------------------------- |
| `text/plain`        | Line content only                                        |
| `application/json`  | JSON with line, line_number, filename, most_frequent_letter |
| `application/xml`   | XML with same fields as JSON                             |

## Examples

```bash
# Upload a file
curl -X POST -F "file=@test.txt" http://127.0.0.1:5000/api/v1/upload

# Random line (plain text)
curl http://127.0.0.1:5000/api/v1/random-line

# Random line (JSON with metadata)
curl -H "Accept: application/json" http://127.0.0.1:5000/api/v1/random-line

# Random line (XML)
curl -H "Accept: application/xml" http://127.0.0.1:5000/api/v1/random-line

# Random line backwards
curl http://127.0.0.1:5000/api/v1/random-line-backwards

# 100 longest lines from all files
curl http://127.0.0.1:5000/api/v1/longest-lines

# 20 longest lines from latest file
curl http://127.0.0.1:5000/api/v1/longest-lines-single
```

## JSON Response Example

```json
{
  "line": "The quick brown fox jumps over the lazy dog",
  "line_number": 42,
  "filename": "sample.txt",
  "most_frequent_letter": "o"
}
```

## Author

Created by **João António**.

Feel free to copy, modify, and use this code however you like.
