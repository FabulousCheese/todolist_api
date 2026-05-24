"""
FastAPI 服务器生命周期管理器
用于在测试框架中启动/停止 Todo List API 服务器
使用独立的内存数据库隔离测试数据
"""
import atexit
import os
import sys
import threading
import time
from pathlib import Path

# 将项目根目录加入 sys.path，确保可以导入 todolist_api 模块
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import uvicorn

from sqlalchemy import create_engine
import os

from sqlalchemy.orm import sessionmaker

import tempfile

# === 测试用临时文件数据库（支持并发写入） ===
_test_db_file = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
_test_db_path = _test_db_file.name
_test_db_file.close()

TEST_DATABASE_URL = f"sqlite:///{_test_db_path}"

test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
)
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

# === 注入测试数据库到 API 模块 ===
import todolist_api.database as api_db
api_db.engine = test_engine
api_db.SessionLocal = TestSessionLocal
api_db.SQLALCHEMY_DATABASE_URL = TEST_DATABASE_URL

from todolist_api.database import Base, get_db
from todolist_api.main import app


class TestServerManager:
    """管理测试服务器的启动和停止"""

    def __init__(self, host="127.0.0.1", port=8000):
        self.host = host
        self.port = port
        self.server = None
        self.thread = None
        self._running = False

    def start(self):
        """在后台线程中启动 uvicorn 服务器"""
        if self._running:
            return

        # 创建所有表
        Base.metadata.create_all(bind=test_engine)

        config = uvicorn.Config(
            app=app,
            host=self.host,
            port=self.port,
            log_level="critical",
            access_log=False,
        )
        self.server = uvicorn.Server(config=config)
        self.thread = threading.Thread(target=self.server.run, daemon=True)
        self.thread.start()
        self._running = True

        # 等待服务器启动就绪
        self._wait_for_server()
        print(f"[ServerManager] Todo List API 测试服务器已启动: http://{self.host}:{self.port}")

    def stop(self):
        """停止服务器并清理临时数据库文件"""
        if self.server and self._running:
            self.server.should_exit = True
            self.thread.join(timeout=5)
            self._running = False
            print("[ServerManager] Todo List API 测试服务器已停止")
        # 清理临时数据库文件
        try:
            if os.path.exists(_test_db_path):
                os.unlink(_test_db_path)
        except Exception:
            pass

    def _wait_for_server(self, timeout=10, interval=0.2):
        """等待服务器启动完毕"""
        import urllib.request
        import urllib.error

        start_time = time.time()
        while time.time() - start_time < timeout:
            try:
                with urllib.request.urlopen(f"http://{self.host}:{self.port}/health", timeout=1):
                    return
            except (urllib.error.URLError, ConnectionRefusedError, OSError):
                time.sleep(interval)
        print("[ServerManager] 警告: 服务器启动超时")

    def reset_database(self):
        """重置测试数据库（删除所有数据并重建表）"""
        Base.metadata.drop_all(bind=test_engine)
        Base.metadata.create_all(bind=test_engine)

    def override_get_db(self):
        """为每个请求提供独立的数据库会话"""
        db = TestSessionLocal()
        try:
            yield db
        finally:
            db.close()


# 全局单例
_server_manager = TestServerManager()


def start_test_server():
    """启动测试服务器（供 conftest.py 调用）"""
    _server_manager.start()


def stop_test_server():
    """停止测试服务器"""
    _server_manager.stop()


def reset_test_database():
    """重置测试数据库"""
    _server_manager.reset_database()


# 注册进程退出时的清理
atexit.register(stop_test_server)
