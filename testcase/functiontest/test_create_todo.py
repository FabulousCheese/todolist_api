import allure
import pytest

from common.readyaml import get_testcase_yaml
from base.apiutil import RequestBase
from base.generateId import m_id, c_id


@allure.feature(next(m_id) + 'Todo List API 单接口测试')
class TestCreateTodo:

    @allure.story(next(c_id) + '创建任务')
    @pytest.mark.parametrize('base_info,testcase', get_testcase_yaml('./testcase_data/functiontest_data/create_todo.yaml'))
    def test_create_todo(self, base_info, testcase):
        allure.dynamic.title(testcase['case_name'])
        RequestBase().specification_yaml(base_info, testcase)
