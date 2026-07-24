# my-app

A simple CRUD API for managing notes, built with Flask.

## Run

```bash
pip install -r requirements.txt
python app.py
```

Server listens on `http://localhost:8000`.

## Run tests

```bash
pip install -r requirements.txt pytest
pytest -q
```

## Endpoints

A note has the fields: `id`, `title`, `content`, `created_at`, `updated_at` (ISO-8601 UTC timestamps). Storage is in-memory per process.

| Method | Path          | Description                | Success      | Failure      |
|--------|---------------|----------------------------|--------------|--------------|
| POST   | `/notes`      | Create a note              | 201 + note   | 400          |
| GET    | `/notes`      | List all notes             | 200 + [note] |              |
| GET    | `/notes/:id`  | Get a note                 | 200 + note   | 404          |
| PUT    | `/notes/:id`  | Update title and/or content| 200 + note   | 404 / 400    |
| DELETE | `/notes/:id`  | Delete a note              | 204          | 404          |

### Examples

```bash
# Create
curl -X POST localhost:8000/notes \
  -H 'Content-Type: application/json' \
  -d '{"title":"Hello","content":"World"}'

# List
curl localhost:8000/notes

# Get
curl localhost:8000/notes/<id>

# Update
curl -X PUT localhost:8000/notes/<id> \
  -H 'Content-Type: application/json' \
  -d '{"title":"Updated"}'

# Delete
curl -X DELETE localhost:8000/notes/<id>
```