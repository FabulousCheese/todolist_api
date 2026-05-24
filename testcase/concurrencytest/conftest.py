"""并发测试配置"""
import pytest
import pytest_asyncio
import httpx
import asyncio


def pytest_configure(config):
    config.addinivalue_line("markers", "slow: 标记慢速测试，可在 CI 中跳过")


@pytest_asyncio.fixture(scope="function")
async def async_client():
    """异步 HTTP 客户端，指向运行的测试服务器"""
    async with httpx.AsyncClient(base_url="http://127.0.0.1:8000") as client:
        yield client
