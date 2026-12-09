"""Validated project configuration and immutable comparisons."""

import re
from collections.abc import Mapping
from dataclasses import dataclass
from os import environ
from pathlib import Path
from urllib.parse import urlsplit

_ENVIRONMENT_SETTINGS = {
    "ATF_UI_ENGINE": "ui.engine",
    "ATF_UI_HEADLESS": "ui.headless",
    "ATF_UI_TIMEOUT_SECONDS": "ui.timeout.seconds",
    "ATF_UI_VIEWPORT_WIDTH": "ui.viewport.width",
    "ATF_UI_VIEWPORT_HEIGHT": "ui.viewport.height",
    "ATF_UI_BROWSER_BINARY": "ui.browser.binary",
    "ATF_UI_DRIVER_BINARY": "ui.driver.binary",
    "ATF_APP_BASE_URL": "app.base.url",
    "ATF_REPORTS_DIRECTORY": "reports.directory",
}


def project_root(start: Path | None = None) -> Path:
    location = (start or Path.cwd()).resolve()
    for candidate in (location, *location.parents):
        if (candidate / "pyproject.toml").is_file() and (candidate / "config/atf.properties").is_file():
            return candidate
    raise ValueError("Start inside an ATF project or supply its root.")


def properties(file: Path) -> dict[str, str]:
    result: dict[str, str] = {}
    for number, line in enumerate(file.read_text(encoding="utf-8-sig").splitlines(), 1):
        text = line.strip()
        if not text or text.startswith(("#", "!")):
            continue
        key, separator, value = text.partition("=")
        key = key.strip()
        if not separator or not key or key in result:
            raise ValueError(f"Expected a unique key=value in {file.name}, line {number}.")
        result[key] = value.strip()
    return result


def local_path(root: Path, value: str, key: str) -> Path:
    path = Path(value)
    if not value or path.anchor or re.match(r"^[A-Za-z]:|^[\\/]", value):
        raise ValueError(f"{key} must name a project-relative path.")
    resolved = (root / path).resolve()
    if resolved == root or not resolved.is_relative_to(root):
        raise ValueError(f"{key} must stay inside the project.")
    return resolved


def http_url(value: str, key: str) -> str:
    url = urlsplit(value)
    if (
        any(character.isspace() for character in value)
        or url.scheme not in {"http", "https"}
        or not url.hostname
        or url.username is not None
        or url.password is not None
        or url.fragment
    ):
        raise ValueError(f"{key} must be an HTTP(S) URL without credentials or a fragment.")
    _ = url.port
    return value


@dataclass(frozen=True, slots=True)
class Configuration:
    root: Path
    engine: str
    headless: bool
    timeout: int
    width: int
    height: int
    base_url: str
    reports: Path
    browser_binary: Path | None = None
    driver_binary: Path | None = None

    @classmethod
    def load(cls, root: Path | None = None, overrides: Mapping[str, str] | None = None) -> "Configuration":
        root = project_root(root)
        environment = {key: environ[name] for name, key in _ENVIRONMENT_SETTINGS.items() if name in environ}
        values = properties(root / "config/atf.properties") | environment | dict(overrides or {})
        required = {
            "ui.engine",
            "ui.headless",
            "ui.timeout.seconds",
            "ui.viewport.width",
            "ui.viewport.height",
            "app.base.url",
            "reports.directory",
        }
        optional = {"ui.browser.binary", "ui.driver.binary"}
        if unknown := values.keys() - required - optional:
            raise ValueError(f"Unknown configuration keys: {', '.join(sorted(unknown))}.")
        if missing := required - values.keys():
            raise ValueError(f"Missing configuration keys: {', '.join(sorted(missing))}.")
        engine = values["ui.engine"]
        if engine not in {"playwright", "selenium"}:
            raise ValueError("ui.engine must be playwright or selenium.")
        headless = values["ui.headless"]
        if headless not in {"true", "false"}:
            raise ValueError("ui.headless must be true or false.")

        def integer(key: str, minimum: int, maximum: int) -> int:
            value = values[key]
            if not re.fullmatch(r"[0-9]{1,5}", value) or not minimum <= int(value) <= maximum:
                raise ValueError(f"{key} must be an integer between {minimum} and {maximum}.")
            return int(value)

        def executable(key: str) -> Path | None:
            if key not in values:
                return None
            binary = local_path(root, values[key], key)
            if not binary.is_file():
                raise ValueError(f"{key} must identify an existing executable file.")
            return binary

        if engine == "playwright" and "ui.driver.binary" in values:
            raise ValueError("ui.driver.binary belongs to Selenium.")
        return cls(
            root,
            engine,
            headless == "true",
            integer("ui.timeout.seconds", 1, 300),
            integer("ui.viewport.width", 320, 3840),
            integer("ui.viewport.height", 200, 2160),
            http_url(values["app.base.url"], "app.base.url"),
            local_path(root, values["reports.directory"], "reports.directory"),
            executable("ui.browser.binary"),
            executable("ui.driver.binary"),
        )


@dataclass(frozen=True, slots=True)
class Comparison:
    name: str
    expected: str
    actual: str
    passed: bool


def compare(name: str, expected: object, actual: object) -> Comparison:
    return Comparison(name, str(expected), str(actual), expected == actual)
