import requests

# 品赞IP代理获取
def zanip() -> str:
    api = "https://service.ipzan.com/xxx"
    res = requests.get(api)
    ip = res.json()["data"]["list"][0]["ip"]
    return ip
