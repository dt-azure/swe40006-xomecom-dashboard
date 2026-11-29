"""Events for CloudWatch: one JSON line on stdout, shipped to /xom/prod/app."""

import json
import threading
import time

import streamlit as st

from dashboard.components.session_heartbeat import get_session_metrics

PUBLISH_INTERVAL_SECONDS = 60


def _emit(event: str, **fields) -> None:
    print(json.dumps({"event": event, **fields}), flush=True)


def _publish_forever() -> None:
    # Runs even with 0 sessions, so a missing line means the dashboard stopped reporting.
    while True:
        time.sleep(PUBLISH_INTERVAL_SECONDS)
        metrics = get_session_metrics()
        if metrics.registry_available:
            _emit("active_sessions", count=metrics.active_count)


@st.cache_resource(show_spinner=False)
def start_session_metrics_publisher() -> bool:
    """Start one publisher thread per process."""
    threading.Thread(target=_publish_forever, name="session-metrics-publisher", daemon=True).start()
    return True


def log_dashboard_error(kind: str, error: Exception) -> None:
    """Record an error the user sees, for the DashboardErrors alarm."""
    _emit("dashboard_error", kind=kind, message=str(error)[:300])
