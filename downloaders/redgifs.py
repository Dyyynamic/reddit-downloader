import redgifs
from downloaders.base import BaseDownloader, DownloadResult
from urllib.parse import urlparse

from logger import log_error, log_info, log_success


class RedgifsDownloader(BaseDownloader):
    def __init__(self):
        self.api = redgifs.API()
        self.api.login()

    def can_handle(self, post):
        host = urlparse(post.url).hostname
        return host in ["redgifs.com", "www.redgifs.com", "v3.redgifs.com"]

    def download(self, post, output_path):
        path = urlparse(post.url).path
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
            file_path = output_path / filename

            try:
                log_info(f"[RedGifs] Downloading {filename} from {url}...")
                self.api.download(gif.urls.hd, file_path)
                log_success(f"[RedGifs] Downloaded {filename}")

                return DownloadResult(
                    success=True,
                    files_downloaded=1,
                    files_failed=0,
                )
            except Exception as _:
                log_error(f"[RedGifs] Failed to download {filename}")

                return DownloadResult(
                    success=False,
                    files_downloaded=0,
                    files_failed=1,
                    error_urls=[url],
                )
