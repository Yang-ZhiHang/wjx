import yaml

def parse_yaml(path: str) -> dict[str, any]:
    with open(path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    return config
