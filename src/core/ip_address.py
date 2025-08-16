import time
import re
import requests
from .config import config


def validate_ip(ip: str) -> bool:
    # ip:port
    pattern = r"^((25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\:\d{1,5}$"
    return re.match(pattern, ip) is not None


# 品赞IP代理获取（有免费额度够用）
def zanip() -> str:
    res = requests.get(config.zanip_api)
    print(res.json())
    ip = res.json()["data"]["list"][0]["ip"]
    port = res.json()["data"]["list"][0]["port"]
    return f"{ip}:{port}"


if __name__ == "__main__":
    # print(zanip())
    # print(validate(zanip()))
    print(round(time.time() * 1000, 0) < 1755309284466)
