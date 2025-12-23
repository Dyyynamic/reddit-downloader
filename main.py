import json
import praw

from download_manager import DownloadManager


def main():
    with open("config.json") as f:
        config = json.load(f)

    reddit = praw.Reddit(**config)

    manager = DownloadManager(reddit, "output")
    manager.download_saved()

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
