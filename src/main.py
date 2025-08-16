from threading import Thread
from service.runner import run
from core.config import config

if __name__ == "__main__":

    threads = []
    for i in range(config.num_threads):
        thread = Thread(target=run, args=(50 + i * 60, 50))
        threads.append(thread)
        print(f"线程 {i + 1} 启动")
        thread.start()

    for thread in threads:
        thread.join()
