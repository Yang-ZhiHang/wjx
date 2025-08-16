import time
import random
import traceback
from selenium import webdriver
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from core.config import config
from core.questions import (
    detect,
    vacant,
    single,
    droplist,
    multiple,
    matrix,
    reorder,
    scale,
)
from core.ip_address import zanip, validate_ip
import threading

cur_num = 0
cur_fail = 0
lock = threading.Lock()


def start(driver: WebDriver):
    q_list = detect(driver)
    single_num = vacant_num = droplist_num = multiple_num = matrix_num = scale_num = 0
    current = 0
    for page_questions in q_list:
        for _ in range(page_questions):
            current += 1
            q_type = driver.find_element(
                By.CSS_SELECTOR, f"#div{current}"
            ).get_attribute("type")

            if q_type in ["1", "2"]:  # 填空题
                vacant(driver, current, vacant_num)
                vacant_num += 1
            elif q_type == "3":  # 单选题
                single(driver, current, single_num)
                single_num += 1
            elif q_type == "4":  # 多选题
                multiple(driver, current, multiple_num)
                multiple_num += 1
            elif q_type == "5":  # 量表题
                scale(driver, current, scale_num)
                scale_num += 1
            elif q_type == "6":  # 矩阵题
                matrix_num = matrix(driver, current, matrix_num)
            elif q_type == "7":  # 下拉框
                droplist(driver, current, droplist_num)
                droplist_num += 1
            elif q_type == "8":  # 滑块题
                driver.find_element(By.CSS_SELECTOR, f"#q{current}").send_keys(
                    random.randint(1, 100)
                )
            elif q_type == "11":  # 排序题
                reorder(driver, current)
            else:
                print(f"第{current}题为不支持题型！")

        time.sleep(1)
        try:
            driver.find_element(By.CSS_SELECTOR, "#divNext").click()
            time.sleep(1)
        except Exception:
            driver.find_element(By.XPATH, '//*[@id="ctlNext"]').click()
    submit(driver)


def submit(driver: WebDriver):
    try:
        # 处理弹窗
        driver.find_element(By.XPATH, '//*[@id="layui-layer1"]/div[3]/a').click()
        time.sleep(1)
    except Exception:
        pass
    try:
        # 智能检测
        driver.find_element(By.XPATH, '//*[@id="SM_BTN_1"]').click()
        time.sleep(1)
    except Exception:
        pass
    try:
        # 滑块验证
        slider = driver.find_element(By.XPATH, '//*[@id="nc_1__scale_text"]/span')
        if slider.text.startswith("请按住滑块"):
            btn = driver.find_element(By.XPATH, '//*[@id="nc_1_n1z"]')
            ActionChains(driver).drag_and_drop_by_offset(
                btn, slider.size["width"], 0
            ).perform()
    except Exception:
        pass


def run(windowX: int, windowY: int):
    global cur_num, cur_fail, lock
    option = webdriver.ChromeOptions()
    option.add_experimental_option("excludeSwitches", ["enable-automation"])
    option.add_experimental_option("useAutomationExtension", False)
    option.add_argument("--ignore-certificate-errors")
    option.add_argument("--ignore-ssl-errors")
    option.add_experimental_option(
        "excludeSwitches", ["enable-automation", "enable-logging"]
    )

    if config.use_ip:
        if validate_ip(zanip()):
            print("IP设置成功, 将使用代理ip填写")
            option.add_argument(f"--proxy-server={zanip()}")
        else:
            print("IP设置失败, 将使用本机ip填写")
            config.use_ip = False

    # 创建线程内共享的 ChromeDriver 实例
    driver = webdriver.Chrome(options=option)
    driver.set_window_size(550, 650)
    driver.set_window_position(x=windowX, y=windowY)
    driver.execute_cdp_cmd(
        "Page.addScriptToEvaluateOnNewDocument",
        {
            "source": 'Object.defineProperty(navigator, "webdriver", {get: () => undefined})'
        },
    )

    while cur_num < config.target_copies:
        try:
            driver.get(config.url)
            initial_url = driver.current_url
            time.sleep(1)
            start(driver)

            if driver.current_url != initial_url:
                cur_num += 1
                print(
                    f"已填写{cur_num}份 - 失败{cur_fail}次 - {time.strftime('%H:%M:%S')}"
                )
        except Exception:
            traceback.print_exc()
            with lock:
                cur_fail += 1
            print(f"已失败{cur_fail}次,超过{config.fail_threshold}次将停止")
            if cur_fail >= config.fail_threshold:
                print("失败次数过多，程序将停止")
                break
    driver.quit()
