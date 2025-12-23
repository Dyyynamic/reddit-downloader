from downloaders.base import BaseDownloader, DownloadResult
from urllib.parse import urlparse

from logger import log_error, log_info, log_success
from transport import download_file


class ImgurDownloader(BaseDownloader):
    def can_handle(self, post):
        host = urlparse(post.url).hostname
        return host == "i.imgur.com"

    def download(self, post, output_path):
        url = post.url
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
        except Exception as _:
            log_error(f"[Imgur] Failed to download {filename}")

            return DownloadResult(
                success=False,
                files_downloaded=0,
                files_failed=1,
                error_urls=[url],
            )
