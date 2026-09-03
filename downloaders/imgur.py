from pathlib import Path
from typing import cast, override
from urllib.parse import urlparse

from praw.models import Submission

from downloaders.base import BaseDownloader, DownloadResult
from logger import log_error, log_info, log_success
from transport import download_file


class ImgurDownloader(BaseDownloader):
    @override
    def can_handle(self, post: Submission) -> bool:
        url = cast(str, post.url)
        host = urlparse(url).hostname
        return host == "i.imgur.com"

    @override
    def download(self, post: Submission, output_path: Path) -> DownloadResult:
        url = cast(str, post.url)
        path = urlparse(url).path
        filename = path.split("/")[-1]  # e.g. file.gif
        extension = filename.split(".")[-1]  # e.g. gif

        # Handle imgur gifv videos
        if extension == "gifv":
            url = url.replace(".gifv", ".mp4")
            filename = filename.replace(".gifv", ".mp4")

        try:
            log_info(f"[Imgur] Downloading {filename} from {url}...")
            download_file(url, output_path, filename)
            log_success(f"[Imgur] Downloaded {filename}")

            return DownloadResult(
                success=True,
                files_downloaded=1,
                files_failed=0,
            )
        except RuntimeError as e:
            log_error(f"[Imgur] Failed to download {filename}: {e}")

            return DownloadResult(
                success=False,
                files_downloaded=0,
                files_failed=1,
                error_urls=[url],
            )
