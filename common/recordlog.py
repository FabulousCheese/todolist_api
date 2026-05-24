import sys

from conf import setting
import logging
import os
import time
from logging.handlers import RotatingFileHandler
import datetime

log_path = setting.FILE_PATH["LOG"]
if not os.path.exists(log_path):
    os.mkdir(log_path)
logfile_name = os.path.join(log_path, "test.{}.logs".format(time.strftime("%Y%m%d")))


class RecordLog:
    """日志模块"""

    def __init__(self):
        self.handle_overdue_log()

    def handle_overdue_log(self):
        """处理过期日志文件"""
        now_time = datetime.datetime.now()
        offset_date = datetime.timedelta(days=-30)
        before_date = (now_time + offset_date).timestamp()
        files = os.listdir(log_path)
        for file in files:
            if os.path.splitext(file)[1]:
                filepath = os.path.join(log_path, file)
                file_create_time = os.path.getctime(filepath)
                if file_create_time < before_date:
                    os.remove(filepath)
                else:
                    continue

    def output_logging(self):
        """获取logger对象"""
        logger = logging.getLogger(__name__)
        if not logger.handlers:
            logger.setLevel(setting.LOG_LEVEL)
            log_format = logging.Formatter(
                '%(levelname)s - %(asctime)s - %(filename)s:%(lineno)d -[%(module)s:%(funcName)s] - %(message)s')
            fh = RotatingFileHandler(filename=logfile_name, mode='a', maxBytes=5242880,
                                     backupCount=7,
                                     encoding='utf-8')
            fh.setLevel(setting.LOG_LEVEL)
            fh.setFormatter(log_format)
            logger.addHandler(fh)
            sh = logging.StreamHandler()
            sh.setLevel(setting.STREAM_LOG_LEVEL)
            sh.setFormatter(log_format)
            logger.addHandler(sh)
        return logger


apilog = RecordLog()
logs = apilog.output_logging()
