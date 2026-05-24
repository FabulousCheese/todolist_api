import allure
import pytest
import requests

from common.readyaml import get_testcase_yaml
from base.apiutil_business import RequestBase
from base.generateId import m_id, c_id
from conf.operationConfig import OperationConfig

conf = OperationConfig()
HOST = conf.get_section_for_data('api_envi', 'host')


@pytest.fixture
def setup_todo():
    resp = requests.post(f"{HOST}/todos", json={"title": "test_delete_todo"},
                         headers={"Content-Type": "application/json"})
    assert resp.status_code == 201


@allure.feature(next(m_id) + 'Todo List API 单接口测试')
class TestDeleteTodo:

    @allure.story(next(c_id) + '删除任务')
    @pytest.mark.parametrize('case_info', get_testcase_yaml('./testcase_data/functiontest_data/delete_todo.yaml'))
    def test_delete_todo(self, setup_todo, case_info):
        allure.dynamic.title(case_info['testCase'][0]['case_name'])
        RequestBase().specification_yaml(case_info)
