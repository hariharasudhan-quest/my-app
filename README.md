# my-app

## Notes CRUD API

A dependency-free Notes CRUD API implemented with the Python standard library.

A note contains:

- `id` — integer
- `title` — string
- `content` — string
- `created_at` — ISO-8601 timestamp
- `updated_at` — ISO-8601 timestamp

### Run

```bash
python3 app.py [port]   # default port 8000
```

### Endpoints

| Method | Path          | Description              |
|--------|---------------|--------------------------|
| POST   | `/notes`      | Create a note            |
| GET    | `/notes`      | List all notes           |
| GET    | `/notes/:id`  | Get a single note        |
| PUT    | `/notes/:id`  | Update a note            |
| DELETE | `/notes/:id`  | Delete a note            |

### Examples

```bash
# Create
curl -X POST localhost:8000/notes \
  -H 'Content-Type: application/json' \
  -d '{"title":"Hello","content":"World"}'

# List
curl localhost:8000/notes

# Get one
curl localhost:8000/notes/1

# Update
curl -X PUT localhost:8000/notes/1 \
  -H 'Content-Type: application/json' \
  -d '{"title":"Updated"}'

# Delete
curl -X DELETE localhost:8000/notes/1
```

### Tests

```bash
python3 -m py_compile app.py test_app.py
python3 -m unittest -v
```

Storage is in-memory; data is reset when the process restarts.