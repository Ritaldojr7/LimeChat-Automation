import os
from datetime import datetime

def ensure_dir(path):
    """Create folder if it doesn't exist."""
    if not os.path.exists(path):
        os.makedirs(path)

def timestamp():
    """Return formatted timestamp."""
    return datetime.now().strftime("%Y%m%d_%H%M%S")

def take_screenshot(driver, folder="screenshots", name_prefix="screenshot"):
    """
    Takes screenshot using Selenium and saves to /screenshots.
    Returns the full saved file path.
    """
    ensure_dir(folder)
    file_path = os.path.join(folder, f"{name_prefix}_{timestamp()}.png")
    driver.save_screenshot(file_path)
    return file_path
