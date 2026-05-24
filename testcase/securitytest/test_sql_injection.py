"""
SQL 注入安全测试
"""
import allure
import pytest
import requests

from common.readyaml import get_testcase_yaml
from base.apiutil_business import RequestBase
from base.generateId import m_id, c_id
from conf.operationConfig import OperationConfig

conf = OperationConfig()
HOST = conf.get_section_for_data('api_envi', 'host')


@allure.feature(next(m_id) + '安全测试 - SQL注入')
class TestSQLInjectionQuery:

    @allure.story(next(c_id) + '查询参数注入')
    @pytest.mark.parametrize('case_info', get_testcase_yaml('./testcase_data/securitytest_data/scenario_sql_injection_query.yaml'))
    def test_query_param_injection(self, case_info):
        allure.dynamic.title(case_info['testCase'][0]['case_name'])
        RequestBase().specification_yaml(case_info)


@allure.feature(next(m_id) + '安全测试 - SQL注入')
class TestSQLInjectionBody:

    INJECTION_PAYLOADS = [
        ("' OR '1'='1", "Basic OR injection"),
        ("'; DROP TABLE todos; --", "Drop table"),
        ("1' OR '1'='1' --", "Comment injection"),
        ("admin'--", "Login bypass pattern"),
        ("1' OR 1=1 #", "Hash comment injection"),
        ("' UNION SELECT * FROM users --", "Union select"),
        ("' UNION ALL SELECT NULL --", "Union null"),
        ("1; DELETE FROM todos", "Stacked delete"),
        ("1; UPDATE todos SET title='hacked'", "Stacked update"),
        ("1; INSERT INTO todos VALUES (999, 'injected')", "Stacked insert"),
        ("1' AND 1=CONVERT(int, (SELECT @@version)) --", "Error-based"),
        ("\\' OR \\'1\\'=\\'1", "Escaped quotes"),
    ]

    @allure.story(next(c_id) + '创建任务时的SQL注入')
    @pytest.mark.parametrize("payload,attack_type", INJECTION_PAYLOADS)
    def test_sql_injection_in_create(self, payload, attack_type):
        allure.dynamic.title(f'{attack_type}')
        initial_resp = requests.get(f"{HOST}/todos")
        initial_count = len(initial_resp.json())

        response = requests.post(f"{HOST}/todos",
                                 json={"title": payload, "priority": "medium"},
                                 headers={"Content-Type": "application/json"})

        if response.status_code == 201:
            todo = response.json()
            assert todo["title"] == payload, f"{attack_type}: 注入修改了数据"
            final_count = len(requests.get(f"{HOST}/todos").json())
            assert final_count == initial_count + 1, f"{attack_type}: 意外的数据变更"

        list_resp = requests.get(f"{HOST}/todos")
        assert list_resp.status_code == 200
