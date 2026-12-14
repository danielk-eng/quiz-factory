"""Часовой пояс приложения: по умолчанию Europe/Moscow, переопределяется APP_TZ."""
import os
import time

from core.env import apply_app_timezone


def test_app_timezone(monkeypatch):
    monkeypatch.delenv("APP_TZ", raising=False)
    apply_app_timezone()
    assert time.tzname[0] == "MSK"
    monkeypatch.setenv("APP_TZ", "UTC")
    apply_app_timezone()
    assert os.environ["TZ"] == "UTC"
