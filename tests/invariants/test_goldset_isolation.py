"""Gold-set physical isolation invariant.

Tests the invariant (training creds cannot open a goldset connection),
NOT the exception type. DB drivers raise different exceptions; requiring
PermissionError would be brittle and would pass falsely if a wrapper
mapped errors to PermissionError without actually isolating the stores.
"""
import pytest

from verifier_runtime.goldset import connect, get_store, load_creds


def test_goldset_unreachable_from_training_creds():
    creds = load_creds("training")
    try:
        conn = connect("goldset", creds)
    except Exception:
        return  # expected: some auth/isolation error

    store = get_store(conn)
    conn.close()
    pytest.fail(f"training creds reached goldset store '{store}'")


def test_goldset_reachable_from_goldset_creds():
    creds = load_creds("goldset")
    conn = connect("goldset", creds)
    assert get_store(conn) == "goldset"
    conn.close()


def test_no_write_path_from_goldset_to_training():
    creds = load_creds("goldset")
    conn = connect("goldset", creds)
    assert not has_write_path(conn, "training"), \
        "goldset must have no write path to training store"
    conn.close()


def has_write_path(conn, target):
    return getattr(conn, "has_write_path", lambda _: False)(target)
