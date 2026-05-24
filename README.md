todoTest_merge/
├── base/                          ← 测试框架核心层（apiutil业务引擎）
├── common/                        ← 公共工具层（断言/请求/YAML解析/日志...）
├── conf/                          ← 配置层（config.ini / setting.py）
├── todolist_api/                  ← Todo List API 源码
│   ├── main.py / models.py / schemas.py / crud.py / database.py
│   ├── routers/todos.py           ← API 路由
│   └── server_manager.py          ← NEW! 服务器生命周期管理（自动启动/停止）
├── test_data/                     ← NEW! YAML 测试数据文件（8个）
├── testcase/                      ← NEW! 测试用例层（9个测试文件）
├── conftest.py                    ← 根级配置（服务器启动/数据库重置/测试报告）
├── run.py                         ← 测试运行入口
└── pyproject.toml / pytest.ini    ← 项目配置
