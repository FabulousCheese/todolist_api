# -*- coding: utf-8 -*-
import time
import warnings

import pytest

from common.readyaml import ReadYamlData
from base.removefile import remove_file
from common.dingRobot import send_dd_msg
from conf.setting import dd_msg
from todolist_api import server_manager

yfd = ReadYamlData()

_last_scenario_class = None


@pytest.fixture(scope="session", autouse=True)
def clear_extract():
    """清除上一次运行的 extract 数据和临时报告文件"""
    warnings.simplefilter('ignore', ResourceWarning)
    yfd.clear_yaml_data()
    remove_file("./report/temp", ['json', 'txt', 'attach', 'properties'])


@pytest.fixture(scope="session", autouse=True)
def start_api_server():
    """启动 Todo List API 测试服务器（会话级别）"""
    server_manager.start_test_server()
    yield
    server_manager.stop_test_server()


@pytest.fixture(autouse=True)
def reset_db_between_tests(request):
    """重置数据库：
    - 普通测试：每次重置
    - 业务场景：只在场景类开始前重置一次，步骤间保持状态"""
    global _last_scenario_class
    marker = request.node.get_closest_marker('business_scenario')
    if marker:
        cls = request.cls
        if _last_scenario_class is not cls:
            _last_scenario_class = cls
            server_manager.reset_test_database()
    else:
        server_manager.reset_test_database()
    yield


def generate_test_summary(terminalreporter):
    """生成测试结果摘要字符串"""
    total = terminalreporter._numcollected
    passed = len(terminalreporter.stats.get('passed', []))
    failed = len(terminalreporter.stats.get('failed', []))
    error = len(terminalreporter.stats.get('error', []))
    skipped = len(terminalreporter.stats.get('skipped', []))
    # 兼容不同pytest版本的session启动时间
    try:
        if hasattr(terminalreporter, '_sessionstarttime'):
            start = terminalreporter._sessionstarttime
            duration = time.time() - start
        elif hasattr(terminalreporter, '_session_start'):
            start = terminalreporter._session_start
            duration = time.time() - start.timestamp() if hasattr(start, 'timestamp') else 0
        else:
            duration = 0
    except Exception:
        duration = 0

    summary = f"""
    自动化测试结果，通知如下，请着重关注测试失败的接口，具体执行结果如下：
    测试用例总数：{total}
    测试通过数：{passed}
    测试失败数：{failed}
    错误数量：{error}
    跳过执行数量：{skipped}
    执行总时长：{duration:.2f}秒
    """
    print(summary)
    return summary


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    """自动收集pytest框架执行的测试结果并打印摘要信息"""
    summary = generate_test_summary(terminalreporter)
    if dd_msg:
        send_dd_msg(summary)
