"""Explicit public configuration only. No implicit process or file reads."""

from __future__ import annotations

from ipaddress import ip_address
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StrictInt,
    ValidationInfo,
    field_validator,
    model_validator,
)

from .forensic_contracts import Device, Text


class ExecutionPolicy(BaseModel):
    """Validated settings for the offline synthetic harness, not an OS sandbox."""

    model_config = ConfigDict(
        frozen=True, extra="forbid", revalidate_instances="always"
    )

    logging_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    offline_only: Literal[True] = True
    max_synthetic_input_bytes: Annotated[
        StrictInt, Field(gt=0, le=16 * 1024 * 1024)
    ] = 1024 * 1024

    @field_validator("offline_only", mode="before")
    @classmethod
    def _require_offline(cls, value: object) -> object:
        if value is not True:
            raise ValueError("offline_only must be the boolean true")
        return value


class Settings(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", populate_by_name=True)

    env: Literal["test", "dev", "development", "production"] = Field(
        alias="DOOMSLIGHT_NSEC_ENV"
    )
    debug: bool = Field(alias="DOOMSLIGHT_NSEC_DEBUG")
    host: Text = Field(alias="DOOMSLIGHT_NSEC_HOST")
    port: int = Field(alias="DOOMSLIGHT_NSEC_PORT", ge=1, le=65535)
    storage_backend: Literal["posix_worm", "s3"] = Field(
        alias="DOOMSLIGHT_NSEC_STORAGE_BACKEND"
    )
    worm_root_dir: Path = Field(alias="DOOMSLIGHT_NSEC_WORM_ROOT_DIR")
    derived_artifacts_dir: Path = Field(alias="DOOMSLIGHT_NSEC_DERIVED_ARTIFACTS_DIR")
    device: Device = Field(alias="DOOMSLIGHT_NSEC_DEVICE")
    fallback_to_cpu: bool = Field(alias="DOOMSLIGHT_NSEC_FALLBACK_TO_CPU")
    models_cache_dir: Path = Field(alias="DOOMSLIGHT_NSEC_MODELS_CACHE_DIR")
    ffmpeg_binary: Text = Field(alias="FFMPEG_BINARY")
    ffprobe_binary: Text | None = Field(default=None, alias="FFPROBE_BINARY")
    exiftool_binary: Text | None = Field(default=None, alias="EXIFTOOL_BINARY")
    tesseract_binary: Text = Field(alias="TESSERACT_BINARY")
    legal_jurisdiction: Text = Field(alias="LEGAL_JURISDICTION")
    default_certificate_type: Text = Field(alias="DEFAULT_CERTIFICATE_TYPE")

    execution_policy: ExecutionPolicy = Field(default_factory=ExecutionPolicy)

    @field_validator("debug", "fallback_to_cpu", mode="before")
    @classmethod
    def _parse_flag(cls, value: object) -> bool:
        if isinstance(value, bool):
            return value
        if isinstance(value, str) and value.lower() in ("true", "false"):
            return value.lower() == "true"
        raise ValueError("expected a Boolean or the text true/false")

    @field_validator("port", mode="before")
    @classmethod
    def _port(cls, value: object) -> object:
        if type(value) is int or (
            isinstance(value, str) and value.isascii() and value.isdecimal()
        ):
            return value
        raise ValueError("expected a decimal TCP port")

    @field_validator(
        "worm_root_dir", "derived_artifacts_dir", "models_cache_dir", mode="before"
    )
    @classmethod
    def _storage_path(cls, value: object) -> object:
        # Check both separator styles, even when validating Windows settings on Linux.
        if isinstance(value, (str, Path)):
            path = str(value)
            if (
                not path.strip()
                or "\x00" in path
                or ".." in path.replace("\\", "/").split("/")
            ):
                raise ValueError("unsafe storage root")
        return value

    @model_validator(mode="after")
    def _local_by_default(self, info: ValidationInfo) -> Self:
        allowed = (
            isinstance(info.context, dict)
            and info.context.get("allow_non_loopback") is True
        )
        if (
            self.env != "production"
            and not allowed
            and self.host.lower() != "localhost"
            and not ip_address(self.host).is_loopback
        ):
            raise ValueError("test and development require a loopback host")
        return self

    @classmethod
    def for_offline_tests(cls, tmp_dir: Path) -> Self:
        return cls.model_validate(
            {
                "env": "test",
                "debug": False,
                "host": "127.0.0.1",
                "port": 8000,
                "storage_backend": "posix_worm",
                "worm_root_dir": tmp_dir / "vault",
                "derived_artifacts_dir": tmp_dir / "derived",
                "models_cache_dir": tmp_dir / "cache",
                "device": "cpu",
                "fallback_to_cpu": True,
                "ffmpeg_binary": "ffmpeg",
                "tesseract_binary": "tesseract",
                "legal_jurisdiction": "INDIA_BSA_2023",
                "default_certificate_type": "SECTION_63_BSA",
            }
        )
