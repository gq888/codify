from __future__ import annotations

import logging
from typing import List

import requests
from pydantic import BaseModel, Field
from langchain_core.tools import tool

BASE_URL = "https://api.open-meteo.com/v1/forecast"
DEFAULT_TIMEOUT_SECONDS = 10

logger = logging.getLogger(__name__)


class WeatherToolInput(BaseModel):
    """天气查询输入参数。

    Attributes:
        latitude: 纬度，范围 -90 ~ 90。
        longitude: 经度，范围 -180 ~ 180。
    """

    latitude: float = Field(..., ge=-90, le=90, description="纬度")
    longitude: float = Field(..., ge=-180, le=180, description="经度")


class WeatherToolOutput(BaseModel):
    """天气查询输出结果。"""

    latitude: float
    longitude: float
    time: str
    temperature_celsius: float
    # 保留原始响应，便于调试或扩展
    raw: dict


def _build_params(latitude: float, longitude: float) -> dict:
    """构造 Open-Meteo API 请求参数。"""
    return {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": "temperature_2m",
        "forecast_days": 1,
    }


@tool("get_weather", args_schema=WeatherToolInput)
def get_weather(latitude: float, longitude: float) -> WeatherToolOutput:
    """查询指定经纬度的未来 24 小时气温（使用 Open-Meteo API）。

    该工具符合 LangChain/LangGraph 工具规范，可直接作为 ToolNode 挂载到图中。
    输入为经纬度，输出包含首条温度信息及原始 JSON 数据。
    """

    params = _build_params(latitude=latitude, longitude=longitude)
    logger.info("WeatherTool sending request", extra={"params": params})

    try:
        response = requests.get(
            BASE_URL,
            params=params,
            timeout=DEFAULT_TIMEOUT_SECONDS,
        )
    except requests.Timeout as exc:
        logger.warning("WeatherTool request timeout", extra={"params": params, "error": str(exc)})
        raise RuntimeError("天气服务请求超时，请稍后重试。") from exc
    except requests.RequestException as exc:
        logger.error("WeatherTool request failed", extra={"params": params, "error": str(exc)})
        raise RuntimeError(f"天气服务请求失败：{exc}") from exc

    if response.status_code != 200:
        logger.error(
            "WeatherTool got non-200 status",
            extra={"status_code": response.status_code, "text": response.text[:500]},
        )
        raise RuntimeError(f"天气服务返回错误状态码：{response.status_code}")

    try:
        data = response.json()
    except ValueError as exc:
        logger.error("WeatherTool JSON decode error", extra={"error": str(exc), "text": response.text[:500]})
        raise RuntimeError("天气服务返回的数据不是合法的 JSON。") from exc

    try:
        hourly = data["hourly"]
        temperatures: List[float] = hourly["temperature_2m"]
        times: List[str] = hourly["time"]

        if not temperatures or not times or len(temperatures) != len(times):
            raise ValueError("temperature_2m/time 列表为空或长度不一致")

        temperature = float(temperatures[0])
        time_str = str(times[0])
    except Exception as exc:  # noqa: BLE001
        logger.error("WeatherTool response schema error", extra={"error": str(exc), "data_sample": str(data)[:500]})
        raise RuntimeError("天气服务返回的数据结构不符合预期。") from exc

    result = WeatherToolOutput(
        latitude=latitude,
        longitude=longitude,
        time=time_str,
        temperature_celsius=temperature,
        raw=data,
    )

    logger.info(
        "WeatherTool succeeded",
        extra={
            "latitude": latitude,
            "longitude": longitude,
            "time": time_str,
            "temperature_celsius": temperature,
        },
    )

    return result
