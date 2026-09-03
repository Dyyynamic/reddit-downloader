import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import cast, final

import praw
from praw.models import Submission, Subreddit

from downloaders.imgur import ImgurDownloader
from downloaders.reddit import RedditDownloader
from downloaders.redgifs import RedgifsDownloader
from logger import log_error


@dataclass
class DownloadSummary:
    start_time: float
    files_downloaded: int = 0
    files_failed: int = 0
    posts_processed: int = 0
    posts_failed: int = 0
    error_urls: list[str] = field(default_factory=list)

    def finish(self) -> float:
        return time.time() - self.start_time


@final
class DownloadManager:
    def __init__(self, reddit: praw.Reddit, base_path: str):
        self.reddit = reddit
        self.base_path = base_path
        self.summary = DownloadSummary(start_time=time.time())

        self.downloaders = [
            ImgurDownloader(),
            RedditDownloader(),
            RedgifsDownloader(),
        ]

    def download_saved(self, unsave: bool = False):
        me = self.reddit.user.me()
        if not me:
            return

        for item in me.saved(limit=1000):
            # Skip non-posts (i.e. comments)
            if not isinstance(item, Submission):
                continue

            self.handle_post(item, unsave)

    def handle_post(self, post: Submission, unsave: bool = False):
        # Determine subreddit-specific path
        subreddit = cast(Subreddit, post.subreddit)
        subreddit_name = subreddit.display_name
        subreddit_path = Path(self.base_path) / subreddit_name

        # Find a downloader
        for downloader in self.downloaders:
            if downloader.can_handle(post):
                result = downloader.download(post, subreddit_path)

                if result.success:
                    self.summary.files_downloaded += result.files_downloaded
                    if unsave:
                        post.unsave()
                else:
                    self.summary.posts_failed += 1
                    self.summary.files_failed += result.files_failed
                    self.summary.error_urls.extend(result.error_urls)

                return

        log_error(f"Host {cast(str, post.url)} is unsupported.")
