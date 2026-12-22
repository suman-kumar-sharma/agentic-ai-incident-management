import pytest
from app.tools import search_logs, inspect_metrics, retrieve_runbook

def test_log_search_detects_error():
    assert search_logs(["ERROR gateway timeout"])["errors"]

def test_metrics_flags_high_error_rate():
    assert inspect_metrics({"error_rate": 0.2})["alerts"]

def test_payment_runbook_is_retrieved():
    assert "Payment runbook" in retrieve_runbook("payment-service")["content"]

def test_invalid_log_entry_fails_validation():
    with pytest.raises(TypeError):
        search_logs([42])
