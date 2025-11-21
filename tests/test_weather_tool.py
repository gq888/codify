from __future__ import annotations

from typing import Any, Dict

import pytest

from langgraph_project.tools.weather import (
    BASE_URL,
    DEFAULT_TIMEOUT_SECONDS,
    WeatherToolOutput,
    get_weather,
)


class _DummyResponse:
    def __init__(self, status_code: int = 200, json_data: Dict[str, Any] | None = None, text: str = "") -> None:
        self.status_code = status_code
        self._json_data = json_data or {}
        self.text = text

    def json(self) -> Dict[str, Any]:  # pragma: no cover - behaviour covered via callers
        return self._json_data


def _sample_weather_payload() -> Dict[str, Any]:
    return {
        "hourly": {
            "time": ["2025-01-01T00:00", "2025-01-01T01:00"],
            "temperature_2m": [20.5, 21.0],
        }
    }


def test_get_weather_success(monkeypatch: pytest.MonkeyPatch) -> None:
    import langgraph_project.tools.weather as weather_mod

    def fake_get(url: str, params: Dict[str, Any], timeout: int) -> _DummyResponse:
        assert url == BASE_URL
        assert pytest.approx(params["latitude"], rel=1e-6) == 52.52
        assert pytest.approx(params["longitude"], rel=1e-6) == 13.41
        assert timeout == DEFAULT_TIMEOUT_SECONDS
        return _DummyResponse(status_code=200, json_data=_sample_weather_payload())

    monkeypatch.setattr(weather_mod.requests, "get", fake_get)

    result = get_weather.invoke({"latitude": 52.52, "longitude": 13.41})

    assert isinstance(result, WeatherToolOutput)
    assert result.latitude == pytest.approx(52.52)
    assert result.longitude == pytest.approx(13.41)
    assert result.temperature_celsius == pytest.approx(20.5)
    assert result.time == "2025-01-01T00:00"
    assert "hourly" in result.raw


def test_get_weather_timeout(monkeypatch: pytest.MonkeyPatch) -> None:
    import langgraph_project.tools.weather as weather_mod

    class _Timeout(Exception):
        pass

    def fake_get(url: str, params: Dict[str, Any], timeout: int) -> _DummyResponse:  # noqa: ARG001
        raise weather_mod.requests.Timeout("request timed out")

    monkeypatch.setattr(weather_mod.requests, "get", fake_get)

    with pytest.raises(RuntimeError) as exc_info:
        get_weather.invoke({"latitude": 0.0, "longitude": 0.0})

    assert "超时" in str(exc_info.value)


def test_get_weather_non_200(monkeypatch: pytest.MonkeyPatch) -> None:
    import langgraph_project.tools.weather as weather_mod

    def fake_get(url: str, params: Dict[str, Any], timeout: int) -> _DummyResponse:  # noqa: ARG001
        return _DummyResponse(status_code=500, text="server error")

    monkeypatch.setattr(weather_mod.requests, "get", fake_get)

    with pytest.raises(RuntimeError) as exc_info:
        get_weather.invoke({"latitude": 0.0, "longitude": 0.0})

    assert "状态码" in str(exc_info.value)


def test_get_weather_invalid_json(monkeypatch: pytest.MonkeyPatch) -> None:
    import langgraph_project.tools.weather as weather_mod

    class _BadJsonResponse(_DummyResponse):
        def json(self) -> Dict[str, Any]:  # pragma: no cover - behaviour covered via exception
            raise ValueError("invalid json")

    def fake_get(url: str, params: Dict[str, Any], timeout: int) -> _DummyResponse:  # noqa: ARG001
        return _BadJsonResponse(status_code=200, text="not json")

    monkeypatch.setattr(weather_mod.requests, "get", fake_get)

    with pytest.raises(RuntimeError) as exc_info:
        get_weather.invoke({"latitude": 0.0, "longitude": 0.0})

    assert "JSON" in str(exc_info.value)


def test_get_weather_unexpected_schema(monkeypatch: pytest.MonkeyPatch) -> None:
    import langgraph_project.tools.weather as weather_mod

    # Missing hourly/temperature_2m keys
    def fake_get(url: str, params: Dict[str, Any], timeout: int) -> _DummyResponse:  # noqa: ARG001
        return _DummyResponse(status_code=200, json_data={"foo": "bar"})

    monkeypatch.setattr(weather_mod.requests, "get", fake_get)

    with pytest.raises(RuntimeError) as exc_info:
        get_weather.invoke({"latitude": 0.0, "longitude": 0.0})

    assert "结构不符合预期" in str(exc_info.value)
