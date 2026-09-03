from pathlib import Path
from typing import TypedDict, cast, override
from urllib.parse import urlparse

from praw.models import Submission

from downloaders.base import BaseDownloader, DownloadResult
from logger import log_error, log_info, log_success
from transport import download_file


class MediaPreview(TypedDict):
    u: str


class GalleryItem(TypedDict):
    p: list[MediaPreview]


class RedditDownloader(BaseDownloader):
    @override
    def can_handle(self, post: Submission) -> bool:
        url = cast(str, post.url)
        host = urlparse(url).hostname
        return host in ["i.reddit.com", "i.redd.it"] or hasattr(post, "is_gallery")

    @override
    def download(self, post: Submission, output_path: Path) -> DownloadResult:
        if hasattr(post, "is_gallery"):
            return self._download_gallery(post, output_path)
        else:
            return self._download_single(post, output_path)

    def _download_single(self, post: Submission, output_path: Path) -> DownloadResult:
        url = cast(str, post.url)
        path = urlparse(url).path
        filename = path.split("/")[-1]  # e.g. file.gif

        try:
            log_info(f"[Reddit] Downloading {filename} from {url}...")
            download_file(url, output_path, filename)
            log_success(f"[Reddit] Downloaded {filename}")

            return DownloadResult(
                success=True,
                files_downloaded=1,
                files_failed=0,
            )
        except RuntimeError as e:
            log_error(f"[Reddit] Failed to download {filename}: {e}")

            return DownloadResult(
                success=False,
                files_downloaded=0,
                files_failed=1,
                error_urls=[url],
            )

    def _download_gallery(self, post: Submission, output_path: Path) -> DownloadResult:
        result = DownloadResult(success=True)

        media_metadata = cast(dict[str, GalleryItem], post.media_metadata)

        for item in media_metadata.items():
            url = item[1]["p"][0]["u"]  # Get url from metadata
            url = url.split("?")[0].replace("preview", "i")  # Reformat url
            filename = url.split("/")[-1]  # e.g. file.gif

            try:
                log_info(f"[Reddit] Downloading {filename} from {url}...")
                download_file(url, output_path, filename)
                log_success(f"[Reddit] Downloaded {filename}")

                result.files_downloaded += 1
            except RuntimeError as e:
                log_error(f"[Reddit] Failed to download {filename}: {e}")

                result.files_failed += 1
                result.error_urls.append(url)
                result.success = False

        return result
