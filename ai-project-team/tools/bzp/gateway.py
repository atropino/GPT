"""Reference authorization boundary. Invoke only from a trusted server."""
from dataclasses import dataclass
from typing import Any, Mapping, Protocol

READ = {
    "search": (set(), {"view", "query", "publication_from", "publication_to",
                       "categories_include", "categories_exclude", "min_score",
                       "page", "page_size", "sort"}),
    "get_notice": ({"object_id"}, set()),
    "get_status": (set(), set()),
    "get_rules": (set(), set()),
    "get_categories": (set(), set()),
}
WRITE = {
    "sync": ({"publication_from", "publication_to"}, set()),
    "set_decision": ({"object_id", "decision"}, set()),
    "set_visibility": ({"object_id", "hidden"}, set()),
    "set_tags": ({"object_id", "mode"}, {"tags"}),
    "upsert_category": ({"name", "keywords"}, {"category_id"}),
    "delete_category": ({"category_id", "confirmed"}, set()),
    "set_rules": ({"rules"}, set()),
    "recalculate": (set(), set()),
    "protect_all": ({"confirmed"}, set()),
}

class Denied(PermissionError):
    pass

class Unavailable(RuntimeError):
    pass

@dataclass(frozen=True)
class Principal:
    # Construct only from verified server-side authentication/authorization.
    actor_id: str
    role: str
    tenant_id: str

class Backend(Protocol):
    def read(self, operation: str, payload: Mapping[str, Any]) -> Any: ...
    def write(self, operation: str, payload: Mapping[str, Any], *,
              actor_id: str, idempotency_key: str) -> Any: ...

class Gateway:
    def __init__(self, *, actors: Mapping[str, str], tenant_id: str,
                 backend: Backend | None):
        # actors: trusted actor-instance ID -> role assignment, tenant scoped.
        self._actors = dict(actors)
        self._tenant_id = tenant_id
        self._backend = backend

    def execute(self, principal: Principal, operation: str,
                payload: Mapping[str, Any]) -> Any:
        if (not isinstance(principal, Principal) or not principal.actor_id
                or not self._tenant_id or principal.tenant_id != self._tenant_id
                or not principal.role or self._actors.get(principal.actor_id) != principal.role):
            raise Denied("Unregistered actor or tenant")
        if operation in READ:
            required, optional = READ[operation]
            writing = False
        elif operation in WRITE and principal.role == "sales":
            required, optional = WRITE[operation]
            writing = True
        else:
            raise Denied("Operation not authorized")
        if not isinstance(payload, Mapping):
            raise ValueError("Expected object payload")
        data = dict(payload)
        allowed = required | optional | ({"idempotency_key"} if writing else set())
        if set(data) - allowed or not required <= set(data):
            raise ValueError("Unexpected or missing fields")
        if writing:
            key = data.pop("idempotency_key", None)
            if not isinstance(key, str) or not key.strip() or len(key) > 128:
                raise ValueError("Idempotency key required")
            if operation in {"delete_category", "protect_all"} and data["confirmed"] is not True:
                raise ValueError("Explicit confirmation required")
        if self._backend is None:
            raise Unavailable("BZP backend not connected")
        # Backend must validate values, enforce tenant binding, preserve read-only
        # semantics, and persist audit + write idempotency transactionally.
        if writing:
            return self._backend.write(operation, data,
                                       actor_id=principal.actor_id, idempotency_key=key)
        return self._backend.read(operation, data)
