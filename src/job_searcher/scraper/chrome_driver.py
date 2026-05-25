"""Resolve a ChromeDriver binary matching the installed Chrome version."""

import logging
import os
import re
import subprocess
from contextlib import contextmanager
from pathlib import Path

from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.driver_finder import DriverFinder
logger = logging.getLogger(__name__)

_DEFAULT_CHROME_MAC = Path(
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
)
_SELENIUM_CACHE = Path.home() / ".cache" / "selenium" / "chromedriver"


@contextmanager
def _path_without_chromedriver():
    """Hide chromedriver on PATH so Selenium Manager downloads the matching build."""
    original = os.environ.get("PATH", "")
    filtered = [
        p
        for p in original.split(os.pathsep)
        if p and not (Path(p) / "chromedriver").is_file()
    ]
    os.environ["PATH"] = os.pathsep.join(filtered) if filtered else "/usr/bin:/bin:/usr/sbin:/sbin"
    try:
        yield
    finally:
        os.environ["PATH"] = original


def _chrome_major_version() -> str | None:
    chrome = _DEFAULT_CHROME_MAC
    if not chrome.is_file():
        return None
    try:
        out = subprocess.run(
            [str(chrome), "--version"],
            capture_output=True,
            text=True,
            check=True,
            timeout=10,
        ).stdout
    except (subprocess.SubprocessError, FileNotFoundError):
        return None
    match = re.search(r"(\d+)\.", out)
    return match.group(1) if match else None


def _cached_driver_for_chrome_major(major: str) -> str | None:
    """Return a Selenium Manager cached driver whose version starts with *major*."""
    platform_dirs = list(_SELENIUM_CACHE.glob("*/"))
    if not platform_dirs:
        return None
    platform_dir = platform_dirs[0]
    candidates: list[tuple[str, Path]] = []
    for version_dir in platform_dir.iterdir():
        driver = version_dir / "chromedriver"
        if driver.is_file() and version_dir.name.startswith(f"{major}."):
            candidates.append((version_dir.name, driver))
    if not candidates:
        return None
    candidates.sort(key=lambda x: x[0], reverse=True)
    return str(candidates[0][1].resolve())


def _selenium_manager_driver() -> str:
    with _path_without_chromedriver():
        options = Options()
        return DriverFinder(Service(), options).get_driver_path()


def _path_driver_mismatch(path: str) -> bool:
    """True if PATH chromedriver major version differs from installed Chrome."""
    major = _chrome_major_version()
    if not major:
        return False
    try:
        out = subprocess.run(
            [path, "--version"],
            capture_output=True,
            text=True,
            check=True,
            timeout=10,
        ).stdout
    except (subprocess.SubprocessError, FileNotFoundError):
        return False
    driver_major = re.search(r"(\d+)\.", out)
    if not driver_major:
        return False
    return driver_major.group(1) != major


def resolve_chromedriver(explicit_path: str | None = None) -> str:
    """
    Return a chromedriver path compatible with the local Chrome install.

    Homebrew often installs a chromedriver on PATH that lags behind Chrome
    (e.g. driver 146 vs Chrome 148). This helper prefers Selenium Manager's
    cached driver and only uses PATH / explicit paths when versions align.
    """
    if explicit_path:
        path = str(Path(explicit_path).expanduser().resolve())
        if not Path(path).is_file():
            raise FileNotFoundError(f"ChromeDriver not found: {path}")
        if _path_driver_mismatch(path):
            logger.warning(
                "SCRAPER_CHROME_EXECUTABLE_PATH may not match Chrome version: %s",
                path,
            )
        logger.info("Using ChromeDriver from SCRAPER_CHROME_EXECUTABLE_PATH: %s", path)
        return path

    path_on_path = shutil_which_chromedriver()
    if path_on_path and not _path_driver_mismatch(path_on_path):
        logger.info("Using ChromeDriver from PATH: %s", path_on_path)
        _log_versions(path_on_path)
        return path_on_path

    if path_on_path:
        logger.warning(
            "Ignoring stale ChromeDriver on PATH (%s); resolving via Selenium Manager",
            path_on_path,
        )

    major = _chrome_major_version()
    if major:
        cached = _cached_driver_for_chrome_major(major)
        if cached:
            logger.info("Using cached Selenium Manager ChromeDriver: %s", cached)
            _log_versions(cached)
            return cached

    driver_path = _selenium_manager_driver()
    logger.info("Using ChromeDriver from Selenium Manager: %s", driver_path)
    _log_versions(driver_path)
    return driver_path


def shutil_which_chromedriver() -> str | None:
    import shutil

    return shutil.which("chromedriver")


def _log_versions(driver_path: str) -> None:
    try:
        driver_ver = subprocess.run(
            [driver_path, "--version"],
            capture_output=True,
            text=True,
            check=True,
            timeout=10,
        ).stdout.strip()
        if _DEFAULT_CHROME_MAC.is_file():
            chrome_ver = subprocess.run(
                [str(_DEFAULT_CHROME_MAC), "--version"],
                capture_output=True,
                text=True,
                check=True,
                timeout=10,
            ).stdout.strip()
            logger.info("%s | %s", driver_ver, chrome_ver)
        else:
            logger.info(driver_ver)
    except (subprocess.SubprocessError, FileNotFoundError):
        pass
