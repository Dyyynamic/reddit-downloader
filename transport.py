import requests
from tqdm import tqdm


def download_file(url, output_path, filename):
    file_path = output_path / filename
    response = requests.get(url, stream=True)
    response.raise_for_status()

    total_size = int(response.headers.get("content-length"), 0)
    block_size = 8192

    with open(file_path, "wb") as f, tqdm(
        total=total_size, unit="B", unit_scale=True, desc=filename, ncols=80
    ) as bar:
        for chunk in response.iter_content(block_size):
            f.write(chunk)
            bar.update(len(chunk))
