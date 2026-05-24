"""
HTTP 安全测试：方法滥用、安全头、CORS
"""
import allure
import pytest

from common.readyaml import get_testcase_yaml
from base.apiutil_business import RequestBase
from base.generateId import m_id, c_id
from conf.operationConfig import OperationConfig
import requests

conf = OperationConfig()
HOST = conf.get_section_for_data('api_envi', 'host')


@allure.feature(next(m_id) + '安全测试 - HTTP安全')
class TestHttpMethodAbuse:

    @allure.story(next(c_id) + 'HTTP方法滥用（PUT/OPTIONS/TRACE/HEAD）')
    @pytest.mark.parametrize('case_info', get_testcase_yaml('./testcase_data/securitytest_data/scenario_http_methods.yaml'))
    def test_method_abuse(self, case_info):
        allure.dynamic.title(case_info['testCase'][0]['case_name'])
        RequestBase().specification_yaml(case_info)


@allure.feature(next(m_id) + '安全测试 - HTTP安全')
class TestSecurityHeaders:

    @allure.story(next(c_id) + '安全头检查')
    def test_security_headers(self):
        response = requests.get(f"{HOST}/todos")
        security_headers = {
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY",
        }
        for header, expected_value in security_headers.items():
            actual = response.headers.get(header)
            if actual:
                assert expected_value in actual, f"{header} 值不正确: {actual}"

    @allure.story(next(c_id) + 'CORS配置')
    def test_cors_configuration(self):
        headers = {
            "Origin": "http://malicious-site.com",
            "Access-Control-Request-Method": "GET",
        }
        response = requests.options(f"{HOST}/todos", headers=headers)
        allow_origin = response.headers.get("Access-Control-Allow-Origin")
        if allow_origin:
            assert allow_origin != "*", "CORS 配置过于宽松"