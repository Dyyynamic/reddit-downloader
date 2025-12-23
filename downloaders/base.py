from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List


@dataclass
class DownloadResult:
    success: bool
    files_downloaded: int = 0
    files_failed: int = 0
    error_urls: List[str] = field(default_factory=list)


class BaseDownloader(ABC):
    @abstractmethod
    def can_handle(self, post) -> bool:
        pass

    @abstractmethod
    def download(self, post, output_path) -> bool:
        pass
