import csv 
import os 
import tempfile
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_FILE = Path(__file__).resolve().parent / "tranco_domains.csv"

API_URL = "https://tranco-list.eu/api/lists/date/latest"

def update_tranco():

    request = urllib.request.Request(
        API_URL, 
        headers= {"User-Agent" : "PhishGuard/1.0"}
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        metadata = __import__("json").load(response)

    if not metadata.get("available"):
        raise RuntimeError("Latest Tranco list is not available")

    list_id = metadata["list_id"]
    download_url = metadata["download"]

    if urlparse(download_url).hostname != "tranco-list.eu":
        raise RuntimeError("Unexpected download URL")

    OUTPUT_FILE.parent.mkdir(parents = True,exist_ok = True)

    temp_file =None

    try:
        with tempfile.NamedTemporaryFile(
            mode = "w",
            encoding= "utf-8",
            newline= "",
            dir = OUTPUT_FILE.parent,
            delete= False
        ) as temp:

            temp_file = Path(temp.name)

            request = urllib.request.Request(
                download_url,
                headers= {"User-Agent": "PhishGuard/1.0"}
        )

            with urllib.request.urlopen(request, timeout= 120) as response:
                reader = csv.reader(
                    line.decode("utf-8")
                    for line in response
            )
            
                writer = csv.writer(temp)
                count = 0

                for row in reader:
                    if len(row) != 2:
                        raise ValueError("Invalid Tranco CSV row")

                    rank = int(row[0])
                    domain = row[1].strip()

                    if rank < 1 or not domain:
                        raise ValueError("Invalid domain entry")

                    writer.writerow([rank, domain])

                    count += 1

        if count == 0:
            raise RuntimeError("Downloaded Tranco list is empty")

        os.replace(temp_file, OUTPUT_FILE)
        print(f"Tranco update successful!")
        print(f"List ID: {list_id}")
        print(f"Domains downloaded: {count}")
        print(f"Saved to: {OUTPUT_FILE}")

    finally:
        if temp_file and temp_file.exists():
            temp_file.unlink


if __name__ == "__main__":
    update_tranco()