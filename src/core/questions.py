import random
import numpy as np
import time
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.common.by import By
from typing import Union, Literal
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from .deepseek import completion
from .config import config


def wait_until_find(
    driver: WebDriver,
    by: Union[Literal["css selector"], Literal["xpath"]],
    selector: str,
    timeout=10,
) -> WebElement:
    return WebDriverWait(driver, timeout).until(
        EC.element_to_be_clickable((by, selector))
    )


def wait_until_find_multi(
    driver: WebDriver,
    by: Union[Literal["css selector"], Literal["xpath"]],
    selector: str,
    timeout=10,
) -> list[WebElement]:
    return WebDriverWait(driver, timeout).until(
        EC.presence_of_all_elements_located((by, selector))
    )


def detect(driver: WebDriver) -> list[int]:
    q_list: list[int] = []
    page_num = len(
        wait_until_find_multi(driver, By.XPATH, '//*[@id="divQuestion"]/fieldset')
    )
    for i in range(1, page_num + 1):
        questions = wait_until_find_multi(
            driver, By.XPATH, f'//*[@id="fieldset{i}"]/div'
        )
        valid_count = sum(
            1 for question in questions if question.get_attribute("topic").isdigit()
        )
        q_list.append(valid_count)
    return q_list


def gap_filling(driver: WebDriver, current: int, index: int):
    if config.ai_completion:
        e_title = wait_until_find(
            driver, By.XPATH, f"//*[@id='div{current}']/div[1]/div[1]"
        )
        content = completion(e_title.text.strip())
        wait_until_find(driver, By.CSS_SELECTOR, f"#q{current}").send_keys(content)
    else:
        content = config.texts[index]
        p = config.texts_prob[index]
        text_index = np.random.choice(a=np.arange(0, len(p)), p=p)
        wait_until_find(driver, By.CSS_SELECTOR, f"#q{current}").send_keys(
            content[text_index]
        )


def single(driver: WebDriver, current: int, index: int):
    xpath = f'//*[@id="div{current}"]/div[2]/div'
    a = wait_until_find_multi(driver, By.XPATH, xpath)
    p = config.single_prob[index]
    if p == -1:
        r = random.randint(1, len(a))
    else:
        assert len(p) == len(a), f"第{current}题参数长度与选项数量不一致！"
        r = np.random.choice(a=np.arange(1, len(a) + 1), p=p)
    e = wait_until_find(
        driver,
        By.CSS_SELECTOR,
        f"#div{current} > div.ui-controlgroup > div:nth-child({r})",
    )
    driver.execute_script("arguments[0].click()", e)


def droplist(driver: WebDriver, current: int, index: int):
    wait_until_find(driver, By.CSS_SELECTOR, f"#select2-q{current}-container").click()
    time.sleep(0.5)
    options = wait_until_find_multi(
        driver, By.XPATH, f"//*[@id='select2-q{current}-results']/li"
    )
    p = config.droplist_prob[index]
    r = np.random.choice(a=np.arange(1, len(options)), p=p)
    wait_until_find(
        driver, By.XPATH, f"//*[@id='select2-q{current}-results']/li[{r + 1}]"
    ).click()


def multiple(driver: WebDriver, current: int, index: int):
    xpath = f'//*[@id="div{current}"]/div[2]/div'
    options = wait_until_find_multi(driver, By.XPATH, xpath)
    mul_list = []
    p = config.multiple_prob[index]
    assert len(options) == len(p), f"第{current}题概率值和选项值不一致"
    while sum(mul_list) < 1:
        mul_list = [
            np.random.choice(a=[0, 1], p=[1 - (item / 100), item / 100]) for item in p
        ]
    for idx, item in enumerate(mul_list):
        if item == 1:
            e = wait_until_find(
                driver,
                By.CSS_SELECTOR,
                f"#div{current} > div.ui-controlgroup > div:nth-child({idx + 1})",
            )
            driver.execute_script("arguments[0].click()", e)


def matrix(driver: WebDriver, current: int, index: int):
    xpath1 = f'//*[@id="divRefTab{current}"]/tbody/tr'
    rows = wait_until_find_multi(driver, By.XPATH, xpath1)
    q_num = sum(1 for tr in rows if tr.get_attribute("rowindex") is not None)
    xpath2 = f'//*[@id="drv{current}_1"]/td'
    cols = wait_until_find_multi(driver, By.XPATH, xpath2)
    for i in range(1, q_num + 1):
        p = config.matrix_prob[index]
        index += 1
        opt = (
            random.randint(2, len(cols))
            if p == -1
            else np.random.choice(a=np.arange(2, len(cols) + 1), p=p)
        )
        wait_until_find(
            driver, By.CSS_SELECTOR, f"#drv{current}_{i} > td:nth-child({opt})"
        ).click()
    return index


def reorder(driver: WebDriver, current):
    items = wait_until_find_multi(driver, By.XPATH, f'//*[@id="div{current}"]/ul/li')
    for j in range(1, len(items) + 1):
        pos = random.randint(j, len(items))
        wait_until_find(
            driver, By.CSS_SELECTOR, f"#div{current} > ul > li:nth-child({pos})"
        ).click()
        time.sleep(0.4)


def scale(driver: WebDriver, current: int, index: int):
    items = wait_until_find_multi(
        driver, By.XPATH, f'//*[@id="div{current}"]/div[2]/div/ul/li'
    )
    p = config.scale_prob[index]
    opt = (
        random.randint(1, len(items))
        if p == -1
        else np.random.choice(a=np.arange(1, len(items) + 1), p=p)
    )
    wait_until_find(
        driver,
        By.CSS_SELECTOR,
        f"#div{current} > div.scale-div > div > ul > li:nth-child({opt})",
    ).click()
