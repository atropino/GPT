import json
from pathlib import Path
import unittest
from tools.bzp.gateway import Gateway, Principal, READ, WRITE, Denied, Unavailable

ROLE_FILE = Path(__file__).resolve().parents[1] / "config" / "actors.json"
ROLES = json.loads(ROLE_FILE.read_text(encoding="utf-8"))["actors"]

class Mock:
    def __init__(self): self.calls = []
    def read(self, operation, payload):
        self.calls.append(("read", operation, payload))
        return {"mock": True}
    def write(self, operation, payload, **meta):
        self.calls.append(("write", operation, payload, meta))
        return {"mock": True}

class AccessTests(unittest.TestCase):
    def setUp(self):
        self.backend = Mock()
        self.gateway = Gateway(actors={a["id"]: a["id"] for a in ROLES},
                               tenant_id="test", backend=self.backend)
    def principal(self, role): return Principal(role, role, "test")
    def test_registered_roles_read(self):
        for role in ROLES:
            self.assertIn("read", role["tools"]["bzp"])
            for operation, (required, _) in READ.items():
                with self.subTest(role=role["id"], operation=operation):
                    self.gateway.execute(self.principal(role["id"]), operation,
                                         {k:"example" for k in required})
        self.assertTrue(all(c[0] == "read" for c in self.backend.calls))
    def test_every_non_sales_role_denied_every_write(self):
        for role in ROLES:
            if role["id"] == "sales": continue
            self.assertEqual(role["tools"]["bzp"], ["read"])
            for operation in WRITE:
                with self.subTest(role=role["id"], operation=operation):
                    with self.assertRaises(Denied):
                        self.gateway.execute(self.principal(role["id"]), operation, {})
        self.assertEqual(self.backend.calls, [])
    def test_sales_can_dispatch_all_write_operations(self):
        for operation, (required, _) in WRITE.items():
            body = {k: True if k == "confirmed" else "example" for k in required}
            body["idempotency_key"] = operation
            self.gateway.execute(self.principal("sales"), operation, body)
        self.assertEqual(len(self.backend.calls), len(WRITE))
        self.assertTrue(all(c[0] == "write" and c[3]["actor_id"] == "sales"
                            for c in self.backend.calls))
    def test_forged_role_denied(self):
        with self.assertRaises(Denied):
            self.gateway.execute(Principal("administrator", "sales", "test"), "sync", {})
    def test_cross_tenant_denied(self):
        with self.assertRaises(Denied):
            self.gateway.execute(Principal("sales", "sales", "other"), "search", {})
    def test_unknown_actor_denied(self):
        with self.assertRaises(Denied):
            self.gateway.execute(self.principal("unknown"), "search", {})
    def test_unknown_operation_denied_even_sales(self):
        with self.assertRaises(Denied):
            self.gateway.execute(self.principal("sales"), "sql", {})
    def test_role_in_payload_denied(self):
        with self.assertRaises(ValueError):
            self.gateway.execute(self.principal("architect"), "search", {"role": "sales"})
    def test_missing_idempotency_denied(self):
        with self.assertRaises(ValueError):
            self.gateway.execute(self.principal("sales"), "recalculate", {})
    def test_confirmation_required(self):
        with self.assertRaises(ValueError):
            self.gateway.execute(self.principal("sales"), "protect_all",
                                 {"confirmed":False,"idempotency_key":"example"})
    def test_missing_backend(self):
        gateway = Gateway(actors={"sales":"sales"}, tenant_id="test", backend=None)
        with self.assertRaises(Unavailable):
            gateway.execute(self.principal("sales"), "search", {})
    def tearDown(self):
        # Individual deny cases must never dispatch any backend call.
        if self._testMethodName not in {"test_registered_roles_read",
                                         "test_sales_can_dispatch_all_write_operations"}:
            self.assertEqual(self.backend.calls, [])

if __name__ == "__main__": unittest.main()
