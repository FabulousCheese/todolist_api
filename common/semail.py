import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from common.recordlog import logs
from conf.operationConfig import OperationConfig


class SendEmail:
    """发送测试报告邮件"""

    def __init__(self):
        self.conf = OperationConfig()
        self.host = self.conf.get_section_for_data('EMAIL', 'host')
        self.port = int(self.conf.get_section_for_data('EMAIL', 'port'))
        self.user = self.conf.get_section_for_data('EMAIL', 'user')
        self.passwd = self.conf.get_section_for_data('EMAIL', 'passwd')
        self.addressee = self.conf.get_section_for_data('EMAIL', 'addressee')
        self.subject = self.conf.get_section_for_data('EMAIL', 'subject')

    def send_email(self, file_path, file_name):
        try:
            em = MIMEMultipart()
            em['from'] = self.user
            em['to'] = self.addressee
            em['subject'] = self.subject
            att = MIMEText(open(os.path.join(file_path, file_name), 'rb').read(), 'base64', 'utf-8')
            att['Content-Type'] = 'application/octet-stream'
            att['Content-Disposition'] = 'attachment; filename=' + file_name
            em.attach(att)
            smtp = smtplib.SMTP()
            smtp.connect(self.host, self.port)
            smtp.login(self.user, self.passwd)
            smtp.sendmail(self.user, self.addressee.split(';'), em.as_string())
            smtp.quit()
            logs.info("邮件发送成功!")
        except Exception as e:
            logs.error(e)
