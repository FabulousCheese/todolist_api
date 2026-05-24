import allure
import pytest

from common.readyaml import get_testcase_yaml
from base.apiutil_business import RequestBase
from base.generateId import m_id, c_id


@allure.feature(next(m_id) + 'Todo List API 业务场景测试')
@pytest.mark.business_scenario
class TestUpdateTodo:

    @allure.story(next(c_id) + '创建任务 → 更新标题/优先级/状态/全部字段 → 更新不存在')
    @pytest.mark.parametrize('case_info', get_testcase_yaml('./testcase_data/functiontest_data/scenario_update_todo.yaml'))
    def test_scenario(self, case_info):
        allure.dynamic.title(case_info['testCase'][0]['case_name'])
        RequestBase().specification_yaml(case_info)
