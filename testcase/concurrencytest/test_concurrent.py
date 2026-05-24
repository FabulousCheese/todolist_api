"""
并发测试 & 边界测试
"""
import allure
import pytest
import asyncio
import time

from common.readyaml import get_testcase_yaml
from base.apiutil import RequestBase as SingleRequestBase
from base.apiutil_business import RequestBase
from base.generateId import m_id, c_id


# ============ YAML 驱动的边界测试 ============

@allure.feature(next(m_id) + '边界测试 - 特殊字符')
class TestSpecialCharacters:

    @allure.story(next(c_id) + '特殊字符创建')
    @pytest.mark.parametrize('case_info', get_testcase_yaml('./testcase_data/concurrencytest_data/scenario_special_chars.yaml'))
    def test_special_chars(self, case_info):
        allure.dynamic.title(case_info['testCase'][0]['case_name'])
        RequestBase().specification_yaml(case_info)


@allure.feature(next(m_id) + '边界测试 - 标题长度')
class TestTitleLength:

    @allure.story(next(c_id) + '标题长度边界')
    @pytest.mark.parametrize('case_info', get_testcase_yaml('./testcase_data/concurrencytest_data/scenario_title_length.yaml'))
    def test_title_length(self, case_info):
        allure.dynamic.title(case_info['testCase'][0]['case_name'])
        RequestBase().specification_yaml(case_info)


# ============ 代码驱动的边界测试 ============

@allure.feature(next(m_id) + '边界测试')
class TestBoundaryConditions:

    @allure.story(next(c_id) + '标题长度梯度测试')
    def test_very_long_title(self):
        from conf.operationConfig import OperationConfig
        conf = OperationConfig()
        host = conf.get_section_for_data('api_envi', 'host')
        import requests
        for length, expected in [(1000, 422), (10000, 422)]:
            title = "A" * length
            resp = requests.post(f"{host}/todos", json={"title": title},
                                 headers={"Content-Type": "application/json"})
            assert resp.status_code == expected, f"长度 {length}: 期望 {expected}, 实际 {resp.status_code}"

    @allure.story(next(c_id) + 'SQL注入安全性（边界测试补充）')
    def test_sql_injection_safety(self):
        from conf.operationConfig import OperationConfig
        conf = OperationConfig()
        host = conf.get_section_for_data('api_envi', 'host')
        import requests
        payloads = [
            ("'; DROP TABLE todos; --", "drop table"),
            ("1' OR '1'='1", "or injection"),
            ("1; DELETE FROM todos WHERE '1'='1", "delete injection"),
            ("' UNION SELECT * FROM users --", "union injection"),
        ]
        initial_count = len(requests.get(f"{host}/todos").json())
        for payload, desc in payloads:
            response = requests.post(f"{host}/todos", json={"title": payload, "priority": "low"},
                                     headers={"Content-Type": "application/json"})
            if response.status_code == 201:
                data = response.json()
                assert data["title"] == payload, f"{desc}: 标题被修改"
                count_after = len(requests.get(f"{host}/todos").json())
                assert count_after == initial_count + 1, f"{desc}: 任务数量异常"
                initial_count = count_after
        assert len(requests.get(f"{host}/todos").json()) == initial_count

    @pytest.mark.slow
    @allure.story(next(c_id) + '大量数据分页性能')
    def test_large_dataset_performance(self):
        from conf.operationConfig import OperationConfig
        conf = OperationConfig()
        host = conf.get_section_for_data('api_envi', 'host')
        import requests
        for i in range(100):
            resp = requests.post(f"{host}/todos", json={"title": f"性能测试任务{i}", "priority": "medium"},
                                 headers={"Content-Type": "application/json"})
            assert resp.status_code == 201
        for skip in range(0, 100, 10):
            start = time.time()
            resp = requests.get(f"{host}/todos?skip={skip}&limit=10")
            elapsed = time.time() - start
            assert resp.status_code == 200
            assert len(resp.json()) <= 10
            assert elapsed < 1.0, f"分页查询超时: skip={skip}, time={elapsed:.2f}s"


# ============ 异步并发测试 ============

class ConcurrentHelper:
    @staticmethod
    async def request(semaphore, client, method, url, **kwargs):
        async with semaphore:
            return await getattr(client, method)(url, **kwargs)


@allure.feature(next(m_id) + '并发测试')
class TestConcurrency:
    """并发测试"""
    pytestmark = pytest.mark.asyncio

    @allure.story(next(c_id) + '同时创建多个任务')
    async def test_concurrent_create_todos(self, async_client):
        num_tasks = 20
        sem = asyncio.Semaphore(3)
        tasks = [
            ConcurrentHelper.request(sem, async_client, "post", "/todos",
                                     json={"title": f"并发任务{i}", "priority": "high"})
            for i in range(num_tasks)
        ]
        results = await asyncio.gather(*tasks)
        success = [r for r in results if r.status_code == 201]
        assert len(success) >= num_tasks * 0.8, f"成功率过低: {len(success)}/{num_tasks}"
        list_resp = await async_client.get("/todos")
        assert len(list_resp.json()) == num_tasks, "数据不完整"

    @allure.story(next(c_id) + '同时更新同一任务')
    async def test_concurrent_update_same_todo(self, async_client):
        resp = await async_client.post("/todos", json={"title": "原始任务"})
        todo_id = resp.json()["id"]
        num_updates = 10
        sem = asyncio.Semaphore(3)
        tasks = [
            ConcurrentHelper.request(sem, async_client, "patch", f"/todos/{todo_id}",
                                     json={"title": f"更新版本{i}"})
            for i in range(num_updates)
        ]
        results = await asyncio.gather(*tasks)
        success = sum(1 for r in results if r.status_code == 200)
        assert success >= num_updates * 0.5, f"更新成功率过低: {success}/{num_updates}"
        final = await async_client.get(f"/todos/{todo_id}")
        assert final.status_code == 200

    @allure.story(next(c_id) + '同时删除和读取任务')
    async def test_concurrent_delete_and_read(self, async_client):
        resp = await async_client.post("/todos", json={"title": "待删除任务"})
        todo_id = resp.json()["id"]
        sem = asyncio.Semaphore(3)
        tasks = (
            [ConcurrentHelper.request(sem, async_client, "delete", f"/todos/{todo_id}")
             for _ in range(5)]
            + [ConcurrentHelper.request(sem, async_client, "get", f"/todos/{todo_id}")
               for _ in range(10)]
        )
        results = await asyncio.gather(*tasks)
        delete_results = [r for r in results if r.status_code == 204]
        read_200 = [r for r in results if r.status_code == 200]
        read_404 = [r for r in results if r.status_code == 404]
        assert len(delete_results) > 0, "至少一个删除应该成功"
        assert len(read_200) + len(read_404) >= 5, "读取请求应全部响应"

    @allure.story(next(c_id) + '同时切换任务状态')
    async def test_concurrent_toggle_status(self, async_client):
        resp = await async_client.post("/todos", json={"title": "切换任务", "completed": False})
        todo_id = resp.json()["id"]
        num_toggles = 20
        sem = asyncio.Semaphore(3)
        tasks = [
            ConcurrentHelper.request(sem, async_client, "post", f"/todos/{todo_id}/toggle")
            for _ in range(num_toggles)
        ]
        results = await asyncio.gather(*tasks)
        success = [r for r in results if r.status_code == 200]
        assert len(success) >= num_toggles * 0.7, f"toggle 成功率过低: {len(success)}/{num_toggles}"

    @allure.story(next(c_id) + '同时创建和查询')
    async def test_concurrent_create_and_list(self, async_client):
        sem = asyncio.Semaphore(3)
        tasks = (
            [ConcurrentHelper.request(sem, async_client, "post", "/todos", json={"title": "并发创建"})
             for _ in range(10)]
            + [ConcurrentHelper.request(sem, async_client, "get", "/todos")
               for _ in range(5)]
        )
        results = await asyncio.gather(*tasks)
        create_ok = sum(1 for r in results if r.status_code == 201)
        list_ok = sum(1 for r in results if r.status_code == 200)
        assert create_ok >= 8, f"创建成功率过低: {create_ok}/10"
        assert list_ok == 5

    @allure.story(next(c_id) + '连接池压力测试')
    async def test_database_connection_pool(self, async_client):
        num_requests = 50
        async def query():
            return await async_client.get("/todos?skip=0&limit=10")
        results = await asyncio.gather(*[query() for _ in range(num_requests)], return_exceptions=True)
        success = sum(1 for r in results if not isinstance(r, Exception) and r.status_code == 200)
        success_rate = success / num_requests
        assert success_rate >= 0.8, f"成功率太低: {success_rate*100:.1f}%"
