from threading import Thread
from core.config import config, validate
from service.runner import run
from core.ip_address import zanip

if __name__ == "__main__":
    if config.use_ip:
        if validate(zanip()):
            print("IP设置成功, 将使用代理ip填写")
        else:
            print("IP设置失败, 将使用本机ip填写")
            config.use_ip = False

    threads = []
    for i in range(config.num_threads):
        thread = Thread(target=run, args=(50 + i * 60, 50))
        threads.append(thread)
        print(f"线程 {i + 1} 启动")
        thread.start()

    for thread in threads:
        thread.join()
