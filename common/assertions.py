import traceback
import allure
import jsonpath
import operator

from common.recordlog import logs



class Assertions:
    """
    接口断言模式，支持
    1）contains  - 响应文本字符串包含模式断言
    2）eq        - 响应结果相等断言
    3）ne        - 响应结果不相等断言
    4）rv        - 响应结果任意值断言
    5）db        - 数据库断言
    6）list_len  - 响应列表长度断言
    """

    def contains_assert(self, value, response, status_code):
        flag = 0
        for assert_key, assert_value in value.items():
            if assert_key == "status_code":
                if assert_value != status_code:
                    flag += 1
                    allure.attach(f"预期结果：{assert_value}\n实际结果：{status_code}", '响应代码断言结果:失败',
                                  attachment_type=allure.attachment_type.TEXT)
                    logs.error("contains断言失败：接口返回码【%s】不等于【%s】" % (status_code, assert_value))
            else:
                resp_list = jsonpath.jsonpath(response, "$..%s" % assert_key)
                if isinstance(resp_list[0], str):
                    resp_list = ''.join(resp_list)
                if resp_list:
                    assert_value_str = str(assert_value) if not isinstance(assert_value, str) else assert_value
                    assert_value = None if assert_value_str.upper() == 'NONE' else assert_value
                    if assert_value in resp_list:
                        logs.info("字符串包含断言成功：预期结果【%s】,实际结果【%s】" % (assert_value, resp_list))
                    else:
                        flag = flag + 1
                        allure.attach(f"预期结果：{assert_value}\n实际结果：{resp_list}", '响应文本断言结果：失败',
                                      attachment_type=allure.attachment_type.TEXT)
                        logs.error("响应文本断言失败：预期结果为【%s】,实际结果为【%s】" % (assert_value, resp_list))
        return flag

    def equal_assert(self, expected_results, actual_results, statuc_code=None):
        flag = 0
        if isinstance(actual_results, dict) and isinstance(expected_results, dict):
            common_keys = list(expected_results.keys() & actual_results.keys())[0]
            new_actual_results = {common_keys: actual_results[common_keys]}
            eq_assert = operator.eq(new_actual_results, expected_results)
            if eq_assert:
                logs.info(f"相等断言成功：接口实际结果：{new_actual_results}，等于预期结果：" + str(expected_results))
                allure.attach(f"预期结果：{str(expected_results)}\n实际结果：{new_actual_results}", '相等断言结果：成功',
                              attachment_type=allure.attachment_type.TEXT)
            else:
                flag += 1
                logs.error(f"相等断言失败：接口实际结果{new_actual_results}，不等于预期结果：" + str(expected_results))
                allure.attach(f"预期结果：{str(expected_results)}\n实际结果：{new_actual_results}", '相等断言结果：失败',
                              attachment_type=allure.attachment_type.TEXT)
        else:
            raise TypeError('相等断言--类型错误，预期结果和接口实际响应结果必须为字典类型！')
        return flag

    def not_equal_assert(self, expected_results, actual_results, statuc_code=None):
        flag = 0
        if isinstance(actual_results, dict) and isinstance(expected_results, dict):
            common_keys = list(expected_results.keys() & actual_results.keys())[0]
            new_actual_results = {common_keys: actual_results[common_keys]}
            eq_assert = operator.ne(new_actual_results, expected_results)
            if eq_assert:
                logs.info(f"不相等断言成功：接口实际结果：{new_actual_results}，不等于预期结果：" + str(expected_results))
                allure.attach(f"预期结果：{str(expected_results)}\n实际结果：{new_actual_results}", '不相等断言结果：成功',
                              attachment_type=allure.attachment_type.TEXT)
            else:
                flag += 1
                logs.error(f"不相等断言失败：接口实际结果{new_actual_results}，等于预期结果：" + str(expected_results))
                allure.attach(f"预期结果：{str(expected_results)}\n实际结果：{new_actual_results}", '不相等断言结果：失败',
                              attachment_type=allure.attachment_type.TEXT)
        else:
            raise TypeError('不相等断言--类型错误，预期结果和接口实际响应结果必须为字典类型！')
        return flag

    def assert_response_any(self, actual_results, expected_results):
        flag = 0
        try:
            exp_key = list(expected_results.keys())[0]
            if exp_key in actual_results:
                act_value = actual_results[exp_key]
                rv_assert = operator.eq(act_value, list(expected_results.values())[0])
                if rv_assert:
                    logs.info("响应结果任意值断言成功")
                else:
                    flag += 1
                    logs.error("响应结果任意值断言失败")
        except Exception as e:
            logs.error(e)
            raise
        return flag

    def assert_response_time(self, res_time, exp_time):
        try:
            assert res_time < exp_time
            return True
        except Exception as e:
            logs.error('接口响应时间[%ss]大于预期时间[%ss]' % (res_time, exp_time))
            raise

    def assert_mysql_data(self, expected_results):
        flag = 0
        from common.connection import ConnectMysql
        conn = ConnectMysql()
        db_value = conn.query_all(expected_results)
        if db_value is not None:
            logs.info("数据库断言成功")
        else:
            flag += 1
            logs.error("数据库断言失败，请检查数据库是否存在该数据！")
        return flag

    def list_len_assert(self, value, response):
        """
        列表长度断言，验证 jsonpath 定位的列表长度是否符合预期
        YAML 格式:
          - list_len: { 'path': '$.items', 'length': 3 }   # $.items 数组长度为3
          - list_len: { 'length': 0 }                        # 根数组长度为0（响应体为 []）
        """
        flag = 0
        try:
            expected_len = value.get('length')
            if expected_len is None:
                logs.error("list_len断言失败：缺少 length 字段")
                return 1

            # 获取待检查的列表
            path = value.get('path')
            if path:
                result = jsonpath.jsonpath(response, path)
                if not result:
                    logs.error(f"list_len断言失败：jsonpath '{path}' 未匹配到数据")
                    allure.attach(f"path: {path}\n预期长度: {expected_len}\n实际: 未匹配", 'list_len断言:失败',
                                  attachment_type=allure.attachment_type.TEXT)
                    return 1
                actual_list = result[0] if isinstance(result, list) and len(result) == 1 else result
            else:
                # 未指定 path，直接用响应体（处理根数组，包括空数组）
                if isinstance(response, list):
                    actual_list = response
                else:
                    logs.error("list_len断言失败：未指定 path，且响应体不是列表")
                    return 1

            if not isinstance(actual_list, list):
                logs.error(f"list_len断言失败：结果不是列表，实际类型: {type(actual_list).__name__}")
                return 1

            actual_len = len(actual_list)
            if actual_len == expected_len:
                logs.info(f"list_len断言成功：预期长度={expected_len}, 实际长度={actual_len}")
                allure.attach(f"预期长度: {expected_len}\n实际长度: {actual_len}", 'list_len断言:成功',
                              attachment_type=allure.attachment_type.TEXT)
            else:
                flag = 1
                logs.error(f"list_len断言失败：预期长度={expected_len}, 实际长度={actual_len}")
                allure.attach(f"预期长度: {expected_len}\n实际长度: {actual_len}", 'list_len断言:失败',
                              attachment_type=allure.attachment_type.TEXT)
        except Exception as e:
            logs.error(f"list_len断言异常：{e}")
            flag = 1
        return flag

    def assert_result(self, expected, response, status_code):
        all_flag = 0
        try:
            logs.info("yaml文件预期结果：%s" % expected)
            for yq in expected:
                for key, value in yq.items():
                    if key == "contains":
                        flag = self.contains_assert(value, response, status_code)
                        all_flag = all_flag + flag
                    elif key == "eq":
                        flag = self.equal_assert(value, response)
                        all_flag = all_flag + flag
                    elif key == 'ne':
                        flag = self.not_equal_assert(value, response)
                        all_flag = all_flag + flag
                    elif key == 'rv':
                        flag = self.assert_response_any(actual_results=response, expected_results=value)
                        all_flag = all_flag + flag
                    elif key == 'db':
                        flag = self.assert_mysql_data(value)
                        all_flag = all_flag + flag
                    elif key == 'list_len':
                        flag = self.list_len_assert(value, response)
                        all_flag = all_flag + flag
                    else:
                        logs.error("不支持此种断言方式")
        except Exception as exceptions:
            logs.error('接口断言异常，请检查yaml预期结果值是否正确填写!')
            raise exceptions
        if all_flag == 0:
            logs.info("测试成功")
            assert True
        else:
            logs.error("测试失败")
            assert False
