from pathlib import Path

import requests
from tqdm import tqdm


def download_file(url: str, output_path: Path, filename: str):
    output_path.mkdir(parents=True, exist_ok=True)
    file_path = output_path / filename

    try:
        with requests.get(url, stream=True, timeout=30) as response:
            response.raise_for_status()

            content_length = response.headers.get("content-length")
            total_size = int(content_length, 10) if content_length else None

            with (
                open(file_path, "wb") as f,
                tqdm(
                    total=total_size, unit="B", unit_scale=True, desc=filename, ncols=80
                ) as bar,
            ):
                for chunk in response.iter_content(chunk_size=8192):
                    _ = f.write(chunk)
                    _ = bar.update(len(chunk))

    except (requests.RequestException, OSError, ValueError) as e:
        # Remove partially downloaded file
        file_path.unlink(missing_ok=True)

        # Remove empty output directory
        try:
            output_path.rmdir()
        except OSError:
            pass

        raise RuntimeError(e)
