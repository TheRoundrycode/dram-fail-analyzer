"""YAML 설정 단일 로더 (SSOT) + 캐시. config/<name>.yaml 을 dict로 반환."""
from functools import lru_cache
from pathlib import Path
import yaml

CONFIG_DIR = Path(__file__).resolve().parents[2] / "config"


@lru_cache(maxsize=None)
def load(name):
    path = CONFIG_DIR / f"{name}.yaml"
    if not path.exists():
        raise FileNotFoundError(f"설정 파일 없음: {path}")
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)
