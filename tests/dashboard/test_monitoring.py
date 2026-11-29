import json

import pytest

from dashboard.components import monitoring
from dashboard.components.session_heartbeat import SessionMetrics


def test_dashboard_error_is_one_json_line(capsys):
    monitoring.log_dashboard_error("data_source", RuntimeError("database down"))

    event = json.loads(capsys.readouterr().out)
    assert event == {"event": "dashboard_error", "kind": "data_source", "message": "database down"}


def test_publisher_emits_active_sessions(monkeypatch, capsys):
    sleeps = iter([None])

    def sleep_once(_seconds):
        if next(sleeps, "stop") == "stop":
            raise StopIteration

    monkeypatch.setattr(monitoring, "get_session_metrics", lambda: SessionMetrics(3, True))
    monkeypatch.setattr(monitoring.time, "sleep", sleep_once)
    with pytest.raises(StopIteration):
        monitoring._publish_forever()

    assert json.loads(capsys.readouterr().out) == {"event": "active_sessions", "count": 3}
