import requests

# 品赞IP代理获取
def zanip():
    api = "https://service.ipzan.com/core-extract?num=1&no=1&minute=1&area=all&pool=quality&secret=123456"
    ip = requests.get(api).text
    return ip.strip()
