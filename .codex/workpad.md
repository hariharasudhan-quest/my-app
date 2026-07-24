# Local Workpad

```text
MacBook-Pro.local:/Users/windows/code/symphony-workspaces/GH-3@3dd7989
```

### Plan

- [x] 1. Scaffold dependency-free Notes CRUD API (`app.py`)
  - [x] 1.1 Note model: id, title, content, created_at, updated_at
  - [x] 1.2 In-memory storage with incremental id
  - [x] 1.3 POST /notes — create
  - [x] 1.4 GET /notes — list
  - [x] 1.5 GET /notes/:id — get one
  - [x] 1.6 PUT /notes/:id — update
  - [x] 1.7 DELETE /notes/:id — delete
  - [x] 1.8 Error handling (404, 400) with JSON
- [x] 2. Tests (`test_app.py`) with stdlib `unittest` + `urllib`
  - [x] 2.1 CRUD happy paths
  - [x] 2.2 404 / 400 error paths
  - [x] 2.3 updated_at changes on PUT
- [x] 3. README usage docs
- [x] 4. Validate: `python3 -m py_compile` + `python3 -m unittest -v`
- [x] 5. Commit, push, open PR with `symphony` label, link to issue

### Acceptance Criteria

- [x] POST /notes creates a note and returns 201 with full note (id, title, content, created_at, updated_at)
- [x] GET /notes returns 200 with array of all notes
- [x] GET /notes/:id returns 200 with the note for existing id; 404 for missing
- [x] PUT /notes/:id updates title/content, refreshes updated_at, keeps created_at; 404 for missing
- [x] DELETE /notes/:id removes the note (204 or 200); subsequent GET returns 404
- [x] All responses are JSON; errors are JSON `{ "error": ... }`
- [x] `python3 -m py_compile app.py test_app.py` succeeds
- [x] `python3 -m unittest -v` passes

### Validation

- [x] targeted tests: `python3 -m py_compile app.py test_app.py && python3 -m unittest -v`

### Notes

- Repo is empty (only README). Prior PR #2 (snake game) used dependency-free Python; matching that convention with stdlib `http.server` for the API and `unittest` for tests.
- 2026-07-24: repo synced to origin/main @3dd7989 (clean).
- 2026-07-24: Found prior session had implemented app.py/test_app.py/README but NOT committed and with an unvalidated bug. `_send()` called `send_header()` before `send_response()`, producing `BadStatusLine` on every request. Fixed by reordering so `send_response` precedes headers.
- 2026-07-24: Validation green: `python3 -m py_compile` ok; `python3 -m unittest -v` => Ran 11 tests in 6.747s OK.

### Confusions

- Prior run left work uncommitted with a latent bug that tests would have caught; assumed good and re-ran validation to confirm before committing.