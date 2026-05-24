"""安全测试配置"""
import pytest


def pytest_configure(config):
    config.addinivalue_line("markers", "slow: 标记慢速测试，可在 CI 中跳过")
