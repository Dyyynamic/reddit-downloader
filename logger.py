import logging
from typing import final


@final
class Colors:
    GREEN = "\033[32m"
    RED = "\033[31m"
    YELLOW = "\033[33m"
    RESET = "\033[0m"


logger = logging.getLogger("reddit_downloader")
logger.setLevel(logging.INFO)

ch = logging.StreamHandler()
formatter = logging.Formatter("%(message)s")
ch.setFormatter(formatter)
logger.addHandler(ch)


def log_success(msg: str):
    logger.info(f"{Colors.GREEN}{msg}{Colors.RESET}")


def log_error(msg: str):
    logger.error(f"{Colors.RED}{msg}{Colors.RESET}")


def log_info(msg: str):
    logger.info(f"{Colors.YELLOW}{msg}{Colors.RESET}")
