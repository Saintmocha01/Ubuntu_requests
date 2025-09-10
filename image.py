import os
import requests
from urllib.parse import urlparse
import hashlib

# Directory for saving images
SAVE_DIR = "Fetched_Images"
os.makedirs(SAVE_DIR, exist_ok=True)

# Store hashes of downloaded images to prevent duplicates
downloaded_hashes = set()

# Max file size (5 MB as precaution)
MAX_SIZE = 5 * 1024 * 1024  

def get_file_hash(content):
    """Generate MD5 hash for file content."""
    return hashlib.md5(content).hexdigest()

def is_safe_response(response):
    """Check if the response is a safe image before saving."""
    content_type = response.headers.get("Content-Type", "")
    if not content_type.startswith("image/"):
        print("⚠️ Not a valid image file.")
        return False

    content_length = response.headers.get("Content-Length")
    if content_length and int(content_length) > MAX_SIZE:
        print("⚠️ File too large, skipping.")
        return False

    return True

def fetch_image(url):
    """Download and save a single image from a given URL."""
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()

        if not is_safe_response(response):
            return

        file_hash = get_file_hash(response.content)
        if file_hash in downloaded_hashes:
            print("⚠️ Duplicate image detected, skipping.")
            return
        downloaded_hashes.add(file_hash)

        # Extract filename or generate one
        parsed_url = urlparse(url)
        filename = os.path.basename(parsed_url.path) or f"image_{len(downloaded_hashes)}.jpg"
        filepath = os.path.join(SAVE_DIR, filename)

        with open(filepath, "wb") as f:
            f.write(response.content)

        print(f"✅ Image saved as {filepath}")

    except requests.exceptions.RequestException as e:
        print(f"⚠️ Error fetching image from {url}: {e}")

def fetch_multiple_images(urls):
    """Download multiple images from a list of URLs."""
    for url in urls:
        fetch_image(url)

if __name__ == "__main__":
    urls = input("Enter image URLs separated by spaces: ").split()
    fetch_multiple_images(urls)
