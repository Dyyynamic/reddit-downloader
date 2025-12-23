import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import List
from downloaders.imgur import ImgurDownloader
from downloaders.reddit import RedditDownloader
from downloaders.redgifs import RedgifsDownloader
from logger import log_error
from praw.models import Submission


@dataclass
class DownloadSummary:
    start_time: float
    files_downloaded: int = 0
    files_failed: int = 0
    posts_processed: int = 0
    posts_failed: int = 0
    error_urls: List[str] = field(default_factory=list)

    def finish(self) -> float:
        return time.time() - self.start_time


class DownloadManager:
    def __init__(self, reddit, base_path):
        self.reddit = reddit
        self.base_path = base_path
        self.summary = DownloadSummary(start_time=time.time())

        self.downloaders = [
            ImgurDownloader(),
            RedditDownloader(),
            RedgifsDownloader(),
        ]

    def download_saved(self, unsave=False):
        for post in self.reddit.user.me().saved(limit=1000):
            self.handle_post(post, unsave)

    def handle_post(self, post, unsave=False):
        # Skip non-posts (eg. comments)
        if not isinstance(post, Submission):
            return

        # Determine subreddit-specific path
        subreddit_name = post.subreddit.display_name
        subreddit_path = Path(self.base_path) / subreddit_name
        subreddit_path.mkdir(parents=True, exist_ok=True)

        # Find a downloader
        for downloader in self.downloaders:
            if downloader.can_handle(post):
                result = downloader.download(post, subreddit_path)

                if result.success:
                    self.summary.files_downloaded += 1
                    if unsave:
                        post.unsave()
                else:
                    self.summary.posts_failed += 1
                    self.summary.files_failed += result.files_failed
                    self.summary.error_urls.extend(result.error_urls)

                return

        log_error(f"Host {post.url} is unsupported.")
