import json
from typing import TypedDict, cast

import praw

from download_manager import DownloadManager


class Config(TypedDict):
    client_id: str
    client_secret: str
    password: str
    user_agent: str
    username: str
    unsave: bool


def main():
    with open("config.json") as f:
        config = cast(Config, json.load(f))

    reddit = praw.Reddit(
        client_id=config["client_id"],
        client_secret=config["client_secret"],
        password=config["password"],
        user_agent=config["user_agent"],
        username=config["username"],
    )

    manager = DownloadManager(reddit, "output")
    manager.download_saved(unsave=config["unsave"])

    summary = manager.summary
    total_time = summary.finish()

    print(f"\nDownloaded {summary.files_downloaded} files.")
    print(f"Program took {total_time:.2f} seconds.")
    print(f"Encountered {summary.files_failed} file error(s).")

    if summary.error_urls:
        print("\nError URLs:")
        for url in summary.error_urls:
            print(url)


if __name__ == "__main__":
    main()
