"""
数据模型完整性安全测试
"""
import allure
import pytest
import time

from common.readyaml import get_testcase_yaml
from base.apiutil import RequestBase as SingleRequestBase
from base.apiutil_business import RequestBase
from base.generateId import m_id, c_id
from conf.operationConfig import OperationConfig
import requests

conf = OperationConfig()
HOST = conf.get_section_for_data('api_envi', 'host')


@allure.feature(next(m_id) + '安全测试 - 模型完整性')
class TestModelIntegrity:

    @allure.story(next(c_id) + '模型字段校验')
    @pytest.mark.parametrize('case_info', get_testcase_yaml('./testcase_data/securitytest_data/scenario_model_integrity.yaml'))
    def test_model_validation(self, case_info):
        allure.dynamic.title(case_info['testCase'][0]['case_name'])
        RequestBase().specification_yaml(case_info)

    @allure.story(next(c_id) + '深度嵌套JSON防御')
    @pytest.mark.parametrize('base_info,testcase', get_testcase_yaml('./testcase_data/securitytest_data/scenario_deep_nested_json.yaml'))
    def test_deep_nested_json(self, base_info, testcase):
        allure.dynamic.title(testcase['case_name'])
        SingleRequestBase().specification_yaml(base_info, testcase)


@allure.feature(next(m_id) + '安全测试 - 模型完整性')
class TestDoSProtection:

    @allure.story(next(c_id) + '大负载DoS防护')
    def test_large_payload_dos(self):
        large_title = "A" * 100000
        start = time.time()
        response = requests.post(f"{HOST}/todos",
                                 json={"title": large_title},
                                 headers={"Content-Type": "application/json"})
        elapsed = time.time() - start
        assert response.status_code in [201, 413, 422], f"大负载导致错误: {response.status_code}"
        assert elapsed < 5.0, f"大负载处理超时: {elapsed:.2f}s"


@allure.feature(next(m_id) + '安全测试 - 模型完整性')
class TestConcurrentDeleteSafety:

    @allure.story(next(c_id) + '重复批量删除安全性')
    def test_concurrent_delete_completed_safety(self):
        for i in range(5):
            requests.post(f"{HOST}/todos",
                          json={"title": f"任务{i}", "completed": i % 2 == 0},
                          headers={"Content-Type": "application/json"})
        requests.delete(f"{HOST}/todos/completed")
        requests.delete(f"{HOST}/todos/completed")
        requests.delete(f"{HOST}/todos/completed")
        remaining = requests.get(f"{HOST}/todos").json()
        for todo in remaining:
            assert todo["completed"] is False, "只应保留未完成任务"
