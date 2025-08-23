import re
import requests


def validate_ip(ip: str) -> bool:
    # ip:port
    pattern = r"^((25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\:\d{1,5}$"
    return re.match(pattern, ip) is not None


# 品赞IP代理获取（有免费额度够用）
def zanip() -> str:
    from config import config
    res = requests.get(config.zanip_api)
    result = res.content.decode('utf-8')
    return result