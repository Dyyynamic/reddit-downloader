from downloaders.base import BaseDownloader, DownloadResult
from urllib.parse import urlparse

from logger import log_error, log_info, log_success
from transport import download_file


class RedditDownloader(BaseDownloader):
    def can_handle(self, post):
        host = urlparse(post.url).hostname
        return host in ["i.reddit.com", "i.redd.it"] or hasattr(post, "is_gallery")

    def download(self, post, output_path):
        if hasattr(post, "is_gallery"):
            return self._download_gallery(post, output_path)
        else:
            return self._download_single(post, output_path)

    def _download_single(self, post, output_path):
        url = post.url
        path = urlparse(post.url).path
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
        except Exception as _:
            log_error(f"[Reddit] Failed to download {filename}")

            return DownloadResult(
                success=False,
                files_downloaded=0,
                files_failed=1,
                error_urls=[url],
            )

    def _download_gallery(self, post, output_path):
        result = DownloadResult(success=True)

        for item in post.media_metadata.items():
            url = item[1]["p"][0]["u"]  # Get url from metadata
            url = url.split("?")[0].replace("preview", "i")  # Reformat url
            filename = url.split("/")[-1]  # e.g. file.gif

            try:
                log_info(f"[Reddit] Downloading {filename} from {url}...")
                download_file(url, output_path, filename)
                log_success(f"[Reddit] Downloaded {filename}")

                result.files_downloaded += 1
            except Exception as _:
                log_error(f"[Reddit] Failed to download {filename}")

                result.files_failed += 1
                result.error_urls.append(url)
                result.success = False

        return result
