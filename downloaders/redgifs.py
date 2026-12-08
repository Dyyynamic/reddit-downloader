from pathlib import Path
from typing import cast, final, override
from urllib.parse import urlparse

import redgifs
from praw.models import Submission

from downloaders.base import BaseDownloader, DownloadResult
from logger import log_error, log_info, log_success


@final
class RedgifsDownloader(BaseDownloader):
    def __init__(self):
        self.api = redgifs.API()
        _ = self.api.login()

    @override
    def can_handle(self, post: Submission) -> bool:
        url = cast(str, post.url)
        host = urlparse(url).hostname
        return host in ["redgifs.com", "www.redgifs.com", "v3.redgifs.com"]

    @override
    def download(self, post: Submission, output_path: Path) -> DownloadResult:
        url = cast(str, post.url)
        path = urlparse(url).path
        redgif_id = path.split("/")[-1]
        filename = redgif_id + ".mp4"

        try:
            gif = self.api.get_gif(redgif_id)
        except redgifs.errors.HTTPException as _:
            return DownloadResult(
                success=False,
                files_downloaded=0,
                files_failed=1,
            )

        if not gif.urls.hd:
            return DownloadResult(
                success=False,
                files_downloaded=0,
                files_failed=1,
            )
        else:
            # Download file
            url = gif.urls.hd
            output_path.mkdir(parents=True, exist_ok=True)
            file_path = output_path / filename

            try:
                log_info(f"[RedGifs] Downloading {filename} from {url}...")
                _ = self.api.download(gif.urls.hd, file_path)
                log_success(f"[RedGifs] Downloaded {filename}")

                return DownloadResult(
                    success=True,
                    files_downloaded=1,
                    files_failed=0,
                )
            except (TypeError, OSError) as _:
                log_error(f"[RedGifs] Failed to download {filename}")

                return DownloadResult(
                    success=False,
                    files_downloaded=0,
                    files_failed=1,
                    error_urls=[url],
                )
