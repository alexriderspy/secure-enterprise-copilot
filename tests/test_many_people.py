"""Twenty people ask at the same moment. Nobody gets an error, and every question lands in the log."""
from concurrent.futures import ThreadPoolExecutor

from kb.audit import AuditLog
from kb.models import Principal
from kb.store import Store


def test_many_people_at_once(tmp_path):
    store, audit = Store(tmp_path / "kb.db"), AuditLog(tmp_path / "kb.db")
    user = Principal("sofia.reyes@cometbikes.example", frozenset({"engineering"}))

    def ask(n):
        store.acl_of("nothing")
        audit.log(user, f"question {n}", [], [], [], 1)
        return len(audit.recent(5))

    with ThreadPoolExecutor(20) as people:
        assert all(people.map(ask, range(200)))
    assert len(audit.recent(500)) == 200
