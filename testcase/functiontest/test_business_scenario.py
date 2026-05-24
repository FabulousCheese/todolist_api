"""
业务场景测试：完整 Todo 生命周期测试
"""
import allure
import pytest
import requests

from base.generateId import m_id, c_id
from conf.operationConfig import OperationConfig

conf = OperationConfig()
HOST = conf.get_section_for_data('api_envi', 'host')


@allure.feature(next(m_id) + 'Todo List API 业务场景测试')
class TestTodoBusinessScenario:

    @allure.story(next(c_id) + '完整生命周期：创建→读取→更新→切换→删除')
    def test_full_lifecycle(self):
        create_resp = requests.post(f"{HOST}/todos",
                                    json={"title": "生命周期任务", "description": "测试完整流程", "priority": "high"},
                                    headers={"Content-Type": "application/json"})
        assert create_resp.status_code == 201
        todo_id = create_resp.json()["id"]
        allure.attach(str(create_resp.json()), '1. 创建任务', allure.attachment_type.TEXT)

        get_resp = requests.get(f"{HOST}/todos/{todo_id}")
        assert get_resp.status_code == 200
        assert get_resp.json()["title"] == "生命周期任务"
        allure.attach(str(get_resp.json()), '2. 获取任务', allure.attachment_type.TEXT)

        update_resp = requests.patch(f"{HOST}/todos/{todo_id}",
                                     json={"title": "已更新", "description": "更新描述"},
                                     headers={"Content-Type": "application/json"})
        assert update_resp.status_code == 200
        assert update_resp.json()["title"] == "已更新"
        allure.attach(str(update_resp.json()), '3. 更新任务', allure.attachment_type.TEXT)

        toggle1 = requests.post(f"{HOST}/todos/{todo_id}/toggle")
        assert toggle1.status_code == 200
        assert toggle1.json()["completed"] is True
        allure.attach(str(toggle1.json()), '4. 切换为已完成', allure.attachment_type.TEXT)

        toggle2 = requests.post(f"{HOST}/todos/{todo_id}/toggle")
        assert toggle2.status_code == 200
        assert toggle2.json()["completed"] is False
        allure.attach(str(toggle2.json()), '5. 切换为未完成', allure.attachment_type.TEXT)

        list_resp = requests.get(f"{HOST}/todos")
        assert list_resp.status_code == 200
        assert len(list_resp.json()) >= 1
        allure.attach(str(list_resp.json()), '6. 获取列表', allure.attachment_type.TEXT)

        del_resp = requests.delete(f"{HOST}/todos/{todo_id}")
        assert del_resp.status_code == 204
        allure.attach('删除成功', '7. 删除任务', allure.attachment_type.TEXT)

        get_del_resp = requests.get(f"{HOST}/todos/{todo_id}")
        assert get_del_resp.status_code == 404
        allure.attach('任务已删除', '8. 验证删除', allure.attachment_type.TEXT)

    @allure.story(next(c_id) + '批量操作场景：创建多个→批量删除已完成')
    def test_batch_operation(self):
        titles = ["任务A", "任务B", "任务C"]
        created_ids = []
        for title in titles:
            resp = requests.post(f"{HOST}/todos", json={"title": title},
                                 headers={"Content-Type": "application/json"})
            assert resp.status_code == 201
            created_ids.append(resp.json()["id"])

        for tid in created_ids[:2]:
            requests.post(f"{HOST}/todos/{tid}/toggle")

        del_resp = requests.delete(f"{HOST}/todos/completed")
        assert del_resp.status_code == 204

        list_resp = requests.get(f"{HOST}/todos")
        remaining = [item for item in list_resp.json()]
        assert len(remaining) == 1
        assert remaining[0]["title"] == "任务C"
        allure.attach(str(list_resp.json()), '批量删除后列表', allure.attachment_type.TEXT)
