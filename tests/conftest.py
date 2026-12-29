import os
import tempfile

# tests never touch the real kb.db or its audit log
os.environ["KB_DB"] = os.path.join(tempfile.mkdtemp(), "app.db")
os.environ["LLM_PRIMARY_BASE_URL"] = ""  # tests only ever call the local model

import pytest  # noqa: E402

from kb.ingest import ingest  # noqa: E402
from kb.models import Principal  # noqa: E402
from kb.store import Store  # noqa: E402

D = "cometbikes.example"
USERS = {
    "sofia": Principal(f"sofia.reyes@{D}", frozenset({"engineering"}), D),
    "jack": Principal(f"jack.turner@{D}", frozenset({"sales"}), D),
    "grace": Principal(f"grace.miller@{D}", frozenset({"hr"}), D),
    "victor": Principal(f"victor.hale@{D}", frozenset({"leadership"}), D),
    "emma": Principal(f"emma.clarke@{D}", frozenset({"security-admins"}), D),
    "outsider": Principal("someone@gmail.com", frozenset(), ""),
}


@pytest.fixture(scope="session")
def store(tmp_path_factory) -> Store:
    s = Store(tmp_path_factory.mktemp("kb") / "test.db")
    ingest(s, verbose=False)
    return s
