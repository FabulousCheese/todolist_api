import requests, json


class DingTalk:
    """钉钉机器人通知"""

    def __init__(self):
        self.url = 'https://oapi.dingtalk.com/robot/send?access_token=替换自己的token'
        self.headers = {'Content-Type': 'application/json;charset=utf-8'}

    def send_msg(self, msg):
        data = {
            "msgtype": "text",
            "text": {"content": msg}
        }
        try:
            res = requests.post(self.url, data=json.dumps(data), headers=self.headers)
            return res.text
        except Exception as e:
            return None


send_dd_msg = DingTalk().send_msg
