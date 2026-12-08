import os

import pytest
import yaml


@pytest.fixture(scope="session")
def gate_current():
    env = os.environ.get("GATE_CURRENT")
    if env:
        return env
    with open("gates.yaml") as f:
        return yaml.safe_load(f)["current"]
