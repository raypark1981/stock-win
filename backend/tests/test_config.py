import pytest

import config


def test_expected_keys_read_from_example():
    keys = config.expected_keys()
    assert "KIS_MODE" in keys
    assert "ANTHROPIC_API_KEY" in keys


def test_kis_mode_paper_ok(monkeypatch):
    monkeypatch.setenv("KIS_MODE", "paper")
    assert config.kis_mode() == "paper"


def test_kis_mode_real_blocked_before_d17(monkeypatch):
    monkeypatch.setenv("KIS_MODE", "real")
    with pytest.raises(config.ConfigError):
        config.kis_mode()


def test_kis_mode_invalid(monkeypatch):
    monkeypatch.setenv("KIS_MODE", "")
    with pytest.raises(config.ConfigError):
        config.kis_mode()
