import os
from constants import WORK_DIR
from utils.parse import parse_yaml

if __name__ == "__main__":
    print("Work directory: {}".format(WORK_DIR))
    config = parse_yaml(os.path.join(WORK_DIR, "config.yaml"))
    print("Config: {}".format(config))
