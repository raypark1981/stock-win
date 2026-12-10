import pytest

import config


def test_expected_keys_read_from_example():
    keys = config.expected_keys()
    assert "KIS_MODE" not in keys  # D50: 모드는 화면에서 선택
    assert "ANTHROPIC_API_KEY" in keys
    assert "KIS_PAPER_ACCOUNT_NO" in keys


def test_select_paper_ok():
    assert config.select_mode("paper") == "paper"


def test_select_real_blocked_before_d17(monkeypatch):
    monkeypatch.setattr(config, "REAL_TRADING_ENABLED", False)
    ok, _ = config.real_mode_available()
    assert ok is False
    with pytest.raises(config.ConfigError):
        config.select_mode("real")


def test_select_real_blocked_without_real_keys(monkeypatch):
    monkeypatch.setattr(config, "REAL_TRADING_ENABLED", True)
    for key in config.REAL_REQUIRED_KEYS:
        monkeypatch.delenv(key, raising=False)
    ok, reason = config.real_mode_available()
    assert ok is False
    assert "KIS_REAL_ACCOUNT_NO" in reason
    with pytest.raises(config.ConfigError):
        config.select_mode("real")


def test_select_real_ok_after_d17_with_keys(monkeypatch):
    monkeypatch.setattr(config, "REAL_TRADING_ENABLED", True)
    for key in config.REAL_REQUIRED_KEYS:
        monkeypatch.setenv(key, "x")
    assert config.select_mode("real") == "real"


def test_select_invalid_mode():
    with pytest.raises(config.ConfigError):
        config.select_mode("")


def test_kis_mode_env_ignored(monkeypatch):
    # .env에 예전 KIS_MODE가 남아 있어도 점검이 멈추지 않는다
    monkeypatch.setenv("KIS_MODE", "real")
    result = config.check()
    assert "kis_mode" not in result
