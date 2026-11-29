# Run from repo root:  python -m unittest tests.test_api -v
# Needs MySQL running and schema loaded. Only touches rows it creates itself.

import base64
import unittest

from werkzeug.security import generate_password_hash

import app as app_module
from backend.db import get_db_connection

USER, PW, PREFIX = "_test_admin", "pw-for-tests", "_t_"
PNG = base64.b64encode(b"\x89PNG\r\n\x1a\n" + b"0" * 50).decode()


def sql(query, params=()):
    con = get_db_connection()
    try:
        with con.cursor() as cur:
            cur.execute(query, params)
        con.commit()
    finally:
        con.close()


def cleanup():
    for t in ("active_items", "archive_items"):
        sql(f"DELETE FROM {t} WHERE label LIKE %s", (PREFIX + "%",))
    sql("DELETE FROM admins WHERE username = %s", (USER,))


class ApiTests(unittest.TestCase):
    def setUp(self):
        cleanup()
        sql("INSERT INTO admins (username, password_hash) VALUES (%s, %s)",
            (USER, generate_password_hash(PW)))
        self.c = app_module.app.test_client()

    def tearDown(self):
        cleanup()

    def login(self):
        r = self.c.post("/api/auth/login", json={"username": USER, "password": PW})
        self.assertEqual(r.status_code, 200)

    def add(self, label="x", **kw):
        body = {"label": PREFIX + label, "type": "Keys", **kw}
        return self.c.post("/api/items", json=body)

    def test_admin_routes_need_login(self):
        for method, path in [("get", "/api/items/active"), ("get", "/api/items/archive"),
                             ("post", "/api/items"), ("post", "/api/items/1/archive"),
                             ("get", "/api/items/active/1/photo"),
                             ("get", "/api/items/archive/1/photo"),
                             ("post", "/api/auth/logout")]:
            self.assertEqual(getattr(self.c, method)(path).status_code, 401, path)

    def test_login(self):
        bad = self.c.post("/api/auth/login", json={"username": USER, "password": "no"})
        self.assertEqual(bad.status_code, 401)
        self.assertIn("error", bad.get_json())
        self.assertFalse(self.c.get("/api/auth/me").get_json()["logged_in"])
        self.login()
        self.assertTrue(self.c.get("/api/auth/me").get_json()["logged_in"])
        self.c.post("/api/auth/logout")
        self.assertEqual(self.c.get("/api/items/active").status_code, 401)

    def test_public_endpoints(self):
        r = self.c.get("/api/item-types")
        self.assertEqual(len(r.get_json()), 10)
        s = self.c.get("/api/public/summary").get_json()
        self.assertEqual(set(s), {"total", "counts_by_type", "recent"})

    def test_add_validation(self):
        self.login()
        self.assertEqual(self.add(type="Nope").status_code, 400)
        self.assertEqual(self.c.post("/api/items", json={"type": "Keys"}).status_code, 400)
        self.assertEqual(self.add(photo=base64.b64encode(b"hello").decode()).status_code, 400)
        big = base64.b64encode(b"\xff\xd8\xff" + b"0" * (3 * 1024 * 1024)).decode()
        self.assertEqual(self.add(photo=big).status_code, 413)

    def test_add_list_photo_archive(self):
        self.login()
        a = self.add("a", photo="data:image/png;base64," + PNG).get_json()["id"]
        b = self.add("b").get_json()["id"]

        items = [i for i in self.c.get("/api/items/active").get_json()
                 if i["label"].startswith(PREFIX)]
        self.assertEqual([i["id"] for i in items], [b, a])  # newest first
        self.assertTrue(all("photo" not in i for i in items))
        self.assertTrue(items[1]["has_photo"] and not items[0]["has_photo"])

        self.assertEqual(self.c.get(f"/api/items/active/{a}/photo").content_type, "image/png")
        self.assertEqual(self.c.get(f"/api/items/active/{b}/photo").status_code, 404)

        self.assertEqual(self.c.post(f"/api/items/{a}/archive").status_code, 200)
        self.assertEqual(self.c.post(f"/api/items/{a}/archive").status_code, 404)
        arch = self.c.get("/api/items/archive").get_json()
        self.assertIn(a, [i["id"] for i in arch])
        self.assertTrue(all("archived_at" in i for i in arch))
        self.assertEqual(self.c.get(f"/api/items/archive/{a}/photo").content_type, "image/png")

    def test_auto_archive(self):
        self.login()
        a = self.add("old").get_json()["id"]
        sql("UPDATE active_items SET created_at = UTC_TIMESTAMP() - INTERVAL 400 DAY "
            "WHERE item_id = %s", (a,))
        self.assertNotIn(a, [i["id"] for i in self.c.get("/api/items/active").get_json()])
        self.assertIn(a, [i["id"] for i in self.c.get("/api/items/archive").get_json()])


if __name__ == "__main__":
    unittest.main()
