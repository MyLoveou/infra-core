from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

CONFIG_ENV = "INFRA_CONFIG"
DEFAULT_CONFIG = "config/config.toml"
_EXE = ".exe" if os.name == "nt" else ""


@dataclass
class RedisConfig:
    url: str = "redis://localhost:6379/0"


@dataclass
class ServiceConfig:
    host: str = "127.0.0.1"
    port: int = 8000
    api_key: str = ""
    cors_origins: list[str] = field(default_factory=list)
    rate_limit_per_minute: int = 0
    max_body_bytes: int = 1_048_576
    lease_ttl: int = 60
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
    imagemagick: str = "magick"
    realesrgan: str = f"realesrgan/realesrgan-ncnn-vulkan{_EXE}"
    realcugan: str = f"realcugan/realcugan-ncnn-vulkan{_EXE}"
    waifu2x: str = f"waifu2x/waifu2x-ncnn-vulkan{_EXE}"
    video2x: str = f"video2x/video2x{_EXE}"
    gfpgan_command: list[str] = field(default_factory=list)
    gfpgan_model: str = "1.3"
    gpu: str = "auto"


@dataclass
class CoverCacheConfig:
    """漫画封面缓存：本地落盘，不随项目分发。"""

    dir: str = ".cache/covers"
    ttl_hours: int = 168
    max_bytes: int = 5_000_000
    enabled: bool = True


@dataclass
class Settings:
    redis: RedisConfig = field(default_factory=RedisConfig)
    service: ServiceConfig = field(default_factory=ServiceConfig)
    ciweimao: CiweimaoConfig = field(default_factory=CiweimaoConfig)
    proxy: ProxyConfig = field(default_factory=ProxyConfig)
    media: MediaConfig = field(default_factory=MediaConfig)
    covers: CoverCacheConfig = field(default_factory=CoverCacheConfig)

    @classmethod
    def load(cls, path: str | Path | None = None) -> Settings:
        cfg_path = Path(path) if path else Path(os.environ.get(CONFIG_ENV, DEFAULT_CONFIG))
        if not cfg_path.exists():
            return _apply_env(cls())
        data = tomllib.loads(cfg_path.read_text(encoding="utf-8"))
        settings = cls(
            redis=RedisConfig(**data.get("redis", {})),
            service=ServiceConfig(**data.get("service", {})),
            ciweimao=CiweimaoConfig(**data.get("ciweimao", {})),
            proxy=ProxyConfig(**data.get("proxy", {})),
            media=MediaConfig(**data.get("media", {})),
            covers=CoverCacheConfig(**data.get("covers", {})),
        )
        return _apply_env(settings)


def _apply_env(settings: Settings) -> Settings:
    env = os.environ
    if env.get("INFRA_REDIS_URL"):
        settings.redis.url = env["INFRA_REDIS_URL"]
    if env.get("INFRA_SERVICE_API_KEY"):
        settings.service.api_key = env["INFRA_SERVICE_API_KEY"]
    if env.get("INFRA_SERVICE_HOST"):
        settings.service.host = env["INFRA_SERVICE_HOST"]
    if env.get("INFRA_SERVICE_PORT"):
        settings.service.port = int(env["INFRA_SERVICE_PORT"])
    if env.get("INFRA_CORS_ORIGINS"):
        settings.service.cors_origins = [
            item.strip() for item in env["INFRA_CORS_ORIGINS"].split(",") if item.strip()
        ]
    if env.get("INFRA_RATE_LIMIT_PER_MINUTE"):
        settings.service.rate_limit_per_minute = int(env["INFRA_RATE_LIMIT_PER_MINUTE"])
    if env.get("INFRA_MEDIA_TOOL_DIR"):
        settings.media.tool_dir = env["INFRA_MEDIA_TOOL_DIR"]
    if env.get("INFRA_COVER_CACHE_DIR"):
        settings.covers.dir = env["INFRA_COVER_CACHE_DIR"]
    return settings
