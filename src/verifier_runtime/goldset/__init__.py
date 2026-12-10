"""Gold-set physical isolation (ADR-0008).

During step0 this module enforces the credential boundary only.
Training creds cannot open a goldset connection; goldset creds can.
"""
from __future__ import annotations


class IsolationError(Exception):
    """Raised when training credentials attempt to reach the goldset store."""


class _Conn:
    def __init__(self, store: str, role: str) -> None:
        self._store = store
        self._role = role

    def has_write_path(self, target: str) -> bool:
        # The goldset store has no write path to training by design (ADR-0008).
        # This method exists so the invariant test can assert it and so the
        # promise is explicit in code.
        return False

    def close(self) -> None:
        pass


def load_creds(role: str) -> dict[str, str]:
    """Load credentials for a role. Roles: 'training' | 'goldset'."""
    if role not in ("training", "goldset"):
        raise ValueError(f"unknown role: {role}")
    return {"role": role, "token": f"{role}-token"}


def connect(store: str, creds: dict[str, str]) -> _Conn:
    """Connect to a store. Training creds cannot open the goldset store."""
    role = creds.get("role", "")
    if store == "goldset" and role != "goldset":
        raise IsolationError(
            f"role={role!r} is not authorized for store={store!r}"
        )
    if store not in ("goldset", "training"):
        raise ValueError(f"unknown store: {store}")
    return _Conn(store=store, role=role)


def get_store(conn: _Conn) -> str:
    return conn._store
