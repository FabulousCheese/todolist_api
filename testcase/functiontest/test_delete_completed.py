import allure
import pytest

from common.readyaml import get_testcase_yaml
from base.apiutil_business import RequestBase
from base.generateId import m_id, c_id


@allure.feature(next(m_id) + 'Todo List API 业务场景测试')
@pytest.mark.business_scenario
class TestDeleteCompleted:

    @allure.story(next(c_id) + '创建数据 → 标记完成 → 批量删除 → 验证数量')
    @pytest.mark.parametrize('case_info', get_testcase_yaml('./testcase_data/functiontest_data/scenario_delete_completed.yaml'))
    def test_scenario(self, case_info):
        allure.dynamic.title(case_info['testCase'][0]['case_name'])
        RequestBase().specification_yaml(case_info)
