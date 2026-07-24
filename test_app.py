"""End-to-end tests for the Notes CRUD API using stdlib only."""

from __future__ import annotations

import json
import threading
import time
import unittest
import urllib.error
import urllib.request

from app import build_server


def _request(method: str, url: str, body: dict | None = None) -> tuple[int, object]:
    data = None if body is None else json.dumps(body).encode("utf-8")
    req = urllib.request.Request(
        url, data=data, method=method
    )
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req) as resp:
            raw = resp.read()
            payload = json.loads(raw) if raw else None
            return resp.status, payload
    except urllib.error.HTTPError as exc:
        raw = exc.read()
        try:
            payload = json.loads(raw) if raw else None
        except ValueError:
            payload = None
        return exc.code, payload


class NotesCRUDTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.server = build_server(0)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        time.sleep(0.1)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()

    def base(self) -> str:
        return f"http://127.0.0.1:{self.port}"

    def test_create_returns_201_with_full_note(self) -> None:
        status, body = _request(
            "POST", f"{self.base()}/notes", {"title": "T1", "content": "C1"}
        )
        self.assertEqual(status, 201)
        self.assertEqual(body["title"], "T1")
        self.assertEqual(body["content"], "C1")
        self.assertIsInstance(body["id"], int)
        self.assertIn("created_at", body)
        self.assertIn("updated_at", body)
        self.assertEqual(body["created_at"], body["updated_at"])

    def test_create_missing_title_400(self) -> None:
        status, body = _request("POST", f"{self.base()}/notes", {"content": "C"})
        self.assertEqual(status, 400)
        self.assertIn("error", body)

    def test_create_invalid_json_400(self) -> None:
        req = urllib.request.Request(
            f"{self.base()}/notes", data=b"{not json", method="POST"
        )
        req.add_header("Content-Type", "application/json")
        try:
            urllib.request.urlopen(req)
        except urllib.error.HTTPError as exc:
            self.assertEqual(exc.code, 400)
            self.assertIn("error", json.loads(exc.read()))
        else:
            self.fail("expected 400")

    def test_list_and_get(self) -> None:
        _, n1 = _request("POST", f"{self.base()}/notes", {"title": "A", "content": "a"})
        _, n2 = _request("POST", f"{self.base()}/notes", {"title": "B", "content": "b"})
        status, lst = _request("GET", f"{self.base()}/notes")
        self.assertEqual(status, 200)
        self.assertTrue(len(lst) >= 2)
        status, got = _request("GET", f"{self.base()}/notes/{n2['id']}")
        self.assertEqual(status, 200)
        self.assertEqual(got["id"], n2["id"])

    def test_get_missing_returns_404(self) -> None:
        status, body = _request("GET", f"{self.base()}/notes/999999")
        self.assertEqual(status, 404)
        self.assertIn("error", body)

    def test_update_refreshes_updated_at(self) -> None:
        _, n = _request(
            "POST", f"{self.base()}/notes", {"title": "Old", "content": "old"}
        )
        time.sleep(1.1)
        status, upd = _request(
            "PUT", f"{self.base()}/notes/{n['id']}", {"title": "New", "content": "new"}
        )
        self.assertEqual(status, 200)
        self.assertEqual(upd["title"], "New")
        self.assertEqual(upd["content"], "new")
        self.assertEqual(upd["created_at"], n["created_at"])
        self.assertGreater(upd["updated_at"], n["updated_at"])

    def test_update_missing_returns_404(self) -> None:
        status, body = _request(
            "PUT", f"{self.base()}/notes/999999", {"title": "x"}
        )
        self.assertEqual(status, 404)
        self.assertIn("error", body)

    def test_update_invalid_title_400(self) -> None:
        _, n = _request("POST", f"{self.base()}/notes", {"title": "ok", "content": "c"})
        status, body = _request(
            "PUT", f"{self.base()}/notes/{n['id']}", {"title": "   "}
        )
        self.assertEqual(status, 400)
        self.assertIn("error", body)

    def test_delete_then_404(self) -> None:
        _, n = _request("POST", f"{self.base()}/notes", {"title": "del", "content": "d"})
        status, _ = _request("DELETE", f"{self.base()}/notes/{n['id']}")
        self.assertEqual(status, 204)
        status, body = _request("GET", f"{self.base()}/notes/{n['id']}")
        self.assertEqual(status, 404)
        self.assertIn("error", body)

    def test_delete_missing_returns_404(self) -> None:
        status, body = _request("DELETE", f"{self.base()}/notes/999999")
        self.assertEqual(status, 404)
        self.assertIn("error", body)

    def test_unknown_route_404(self) -> None:
        status, body = _request("GET", f"{self.base()}/nope")
        self.assertEqual(status, 404)
        self.assertIn("error", body)


if __name__ == "__main__":
    unittest.main(verbosity=2)