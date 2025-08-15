import os
import re
from utils.parse import parse_yaml
from constants import WORK_DIR


def validate(ip: str) -> bool:
    pattern = r"^((25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)"
    return re.match(pattern, ip) is not None


class Config:
    def __init__(self, config_path):
        self.config = parse_yaml(config_path)

        # 基本配置
        self.url = self.config.get("url")
        self.target_copies = self.config.get("target_copies", 5)
        self.fail_threshold = self.config.get("fail_threshold", 2)
        self.num_threads = self.config.get("num_threads", 4)
        self.use_ip = self.config.get("use_ip", False)

        # 加载概率参数
        self.single_prob = list(self.config.get("single_probability", {}).values())
        self.droplist_prob = list(self.config.get("droplist_probability", {}).values())
        self.multiple_prob = list(self.config.get("multiple_probability", {}).values())
        self.matrix_prob = list(self.config.get("matrix_probability", {}).values())
        self.scale_prob = list(self.config.get("scale_probability", {}).values())
        self.texts = list(self.config.get("texts", {}).values())
        self.texts_prob = list(self.config.get("texts_probability", {}).values())

        # 参数归一化
        self.normalize_probs()

    def normalize_probs(self):
        for prob in [
            self.single_prob,
            self.matrix_prob,
            self.droplist_prob,
            self.scale_prob,
            self.texts_prob,
        ]:
            for i in range(len(prob)):
                if isinstance(prob[i], list):
                    prob_sum = sum(prob[i])
                    prob[i] = [x / prob_sum for x in prob[i]]


config = Config(os.path.join(WORK_DIR, "config.yaml"))
