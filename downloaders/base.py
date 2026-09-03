from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path

from praw.models import Submission


@dataclass
class DownloadResult:
    success: bool
    files_downloaded: int = 0
    files_failed: int = 0
    error_urls: list[str] = field(default_factory=list)


class BaseDownloader(ABC):
    @abstractmethod
    def can_handle(self, post: Submission) -> bool:
        pass

    @abstractmethod
    def download(self, post: Submission, output_path: Path) -> DownloadResult:
        pass
