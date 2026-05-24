"""
XSS 安全测试
"""
import allure
import pytest

from common.readyaml import get_testcase_yaml
from base.apiutil_business import RequestBase
from base.generateId import m_id, c_id


@allure.feature(next(m_id) + '安全测试 - XSS防护')
@pytest.mark.business_scenario
class TestStoredXSS:

    @allure.story(next(c_id) + '存储型XSS-创建及列表/内容类型验证')
    @pytest.mark.parametrize('case_info', get_testcase_yaml('./testcase_data/securitytest_data/scenario_xss_stored.yaml'))
    def test_stored_xss(self, case_info):
        allure.dynamic.title(case_info['testCase'][0]['case_name'])
        RequestBase().specification_yaml(case_info)

    @allure.story(next(c_id) + 'XSS数据列表安全及内容类型验证')
    @pytest.mark.parametrize('case_info', get_testcase_yaml('./testcase_data/securitytest_data/scenario_xss_safety.yaml'))
    def test_xss_safety(self, case_info):
        allure.dynamic.title(case_info['testCase'][0]['case_name'])
        RequestBase().specification_yaml(case_info)
