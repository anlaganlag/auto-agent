"""
HTTP 请求工具
"""

import json
from typing import Optional, Any
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError


def http_get(
    url: str,
    headers: Optional[dict] = None,
    timeout: int = 30,
) -> str:
    """
    发送 HTTP GET 请求

    Args:
        url: 请求 URL
        headers: 请求头
        timeout: 超时时间（秒）

    Returns:
        响应内容
    """
    req = Request(url, method="GET")

    if headers:
        for key, value in headers.items():
            req.add_header(key, value)

    try:
        with urlopen(req, timeout=timeout) as response:
            content = response.read().decode("utf-8")
            return content

    except HTTPError as e:
        return f"HTTP Error {e.code}: {e.reason}"
    except URLError as e:
        return f"URL Error: {e.reason}"
    except Exception as e:
        return f"Request Error: {e}"


def http_post(
    url: str,
    data: Any = None,
    json_data: Optional[dict] = None,
    headers: Optional[dict] = None,
    timeout: int = 30,
) -> str:
    """
    发送 HTTP POST 请求

    Args:
        url: 请求 URL
        data: 表单数据
        json_data: JSON 数据
        headers: 请求头
        timeout: 超时时间（秒）

    Returns:
        响应内容
    """
    req = Request(url, method="POST")

    # 设置请求头
    if headers:
        for key, value in headers.items():
            req.add_header(key, value)

    # 设置数据
    body = None
    if json_data:
        body = json.dumps(json_data).encode("utf-8")
        req.add_header("Content-Type", "application/json")
    elif data:
        body = str(data).encode("utf-8")

    try:
        with urlopen(req, data=body, timeout=timeout) as response:
            content = response.read().decode("utf-8")
            return content

    except HTTPError as e:
        return f"HTTP Error {e.code}: {e.reason}"
    except URLError as e:
        return f"URL Error: {e.reason}"
    except Exception as e:
        return f"Request Error: {e}"


def http_request(
    url: str,
    method: str = "GET",
    headers: Optional[dict] = None,
    data: Any = None,
    timeout: int = 30,
) -> str:
    """
    发送 HTTP 请求

    Args:
        url: 请求 URL
        method: 请求方法
        headers: 请求头
        data: 请求数据
        timeout: 超时时间（秒）

    Returns:
        响应内容
    """
    req = Request(url, method=method.upper())

    if headers:
        for key, value in headers.items():
            req.add_header(key, value)

    body = None
    if data:
        if isinstance(data, dict):
            body = json.dumps(data).encode("utf-8")
            req.add_header("Content-Type", "application/json")
        else:
            body = str(data).encode("utf-8")

    try:
        with urlopen(req, data=body, timeout=timeout) as response:
            return response.read().decode("utf-8")

    except HTTPError as e:
        return f"HTTP Error {e.code}: {e.reason}"
    except URLError as e:
        return f"URL Error: {e.reason}"
    except Exception as e:
        return f"Request Error: {e}"


def get_tools(timeout: int = 30) -> dict:
    """获取 HTTP 工具"""
    return {
        "http_get": lambda url, headers=None: http_get(url, headers, timeout),
        "http_post": lambda url, data=None, json_data=None, headers=None: http_post(
            url, data, json_data, headers, timeout
        ),
        "http_request": lambda url, method="GET", headers=None, data=None: http_request(
            url, method, headers, data, timeout
        ),
    }
