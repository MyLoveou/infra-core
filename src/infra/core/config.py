from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

CONFIG_ENV = "INFRA_CONFIG"
DEFAULT_CONFIG = "config/config.toml"


@dataclass
class RedisConfig:
    url: str = "redis://localhost:6379/0"


@dataclass
class ServiceConfig:
    host: str = "0.0.0.0"
    port: int = 8000
    api_key: str = ""
    replenish_interval: int = 60
    replenish_target: int = 100


@dataclass
class CiweimaoConfig:
    username: str = ""
    password: str = ""
    api_key: str = ""


@dataclass
class ProxyConfig:
    source_url: str = ""
    test_url: str = "https://www.baidu.com"
    test_timeout: float = 10.0


@dataclass
class MediaConfig:
    tool_dir: str = "tools/media"
    ffmpeg: str = "ffmpeg"
    ffprobe: str = "ffprobe"
    realesrgan: str = "realesrgan/realesrgan-ncnn-vulkan.exe"
    realcugan: str = "realcugan/realcugan-ncnn-vulkan.exe"
    waifu2x: str = "waifu2x/waifu2x-ncnn-vulkan.exe"
    video2x: str = "video2x/video2x.exe"
    gfpgan_command: list[str] = field(default_factory=list)
    gfpgan_model: str = "1.3"
    gpu: str = "auto"


@dataclass
class Settings:
    redis: RedisConfig = field(default_factory=RedisConfig)
    service: ServiceConfig = field(default_factory=ServiceConfig)
    ciweimao: CiweimaoConfig = field(default_factory=CiweimaoConfig)
    proxy: ProxyConfig = field(default_factory=ProxyConfig)
    media: MediaConfig = field(default_factory=MediaConfig)

    @classmethod
    def load(cls, path: str | Path | None = None) -> Settings:
        cfg_path = Path(path) if path else Path(os.environ.get(CONFIG_ENV, DEFAULT_CONFIG))
        if not cfg_path.exists():
            return cls()
        data = tomllib.loads(cfg_path.read_text(encoding="utf-8"))
        return cls(
            redis=RedisConfig(**data.get("redis", {})),
            service=ServiceConfig(**data.get("service", {})),
            ciweimao=CiweimaoConfig(**data.get("ciweimao", {})),
            proxy=ProxyConfig(**data.get("proxy", {})),
            media=MediaConfig(**data.get("media", {})),
        )
