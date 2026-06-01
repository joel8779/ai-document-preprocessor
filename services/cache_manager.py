import os
import hashlib
import shutil
import logging

logger = logging.getLogger("AIPreprocessor")

class CacheManager:
    """Manages high-speed document caching using file content MD5 hashes.
    
    Stores and retrieves cached raw and cleaned Markdown text blocks, bypassing
    expensive file parsers on repeat conversions.
    """

    def __init__(self, cache_dir: str = ".cache"):
        self.cache_dir = cache_dir
        os.makedirs(self.cache_dir, exist_ok=True)

    def calculate_hash(self, file_path: str) -> str:
        """Computes a high-speed MD5 content hash for the selected file."""
        if not os.path.exists(file_path):
            return ""
        hasher = hashlib.md5()
        # Read in 64KB chunks to maintain small memory footprints
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                hasher.update(chunk)
        return hasher.hexdigest()

    def calculate_settings_hash(self, settings: dict) -> str:
        """Computes a high-speed MD5 hash for the pipeline settings."""
        settings_str = "|".join(f"{k}:{v}" for k, v in sorted(settings.items()))
        return hashlib.md5(settings_str.encode("utf-8")).hexdigest()

    def get_cached_contents(self, cache_key: str) -> tuple[str, str]:
        """Retrieves raw and cleaned markdown if cache hits exist.
        
        Returns:
            Tuple of (raw_markdown, cleaned_markdown), or ("", "") on cache miss.
        """
        if not cache_key:
            return "", ""

        raw_path = os.path.join(self.cache_dir, f"{cache_key}_raw.md")
        clean_path = os.path.join(self.cache_dir, f"{cache_key}_clean.md")

        if os.path.exists(raw_path) and os.path.exists(clean_path):
            try:
                with open(raw_path, "r", encoding="utf-8") as f:
                    raw_content = f.read()
                with open(clean_path, "r", encoding="utf-8") as f:
                    clean_content = f.read()
                logger.info(f"Cache hit: {cache_key}")
                return raw_content, clean_content
            except Exception as e:
                logger.error(f"Failed to read cache files for cache key {cache_key}: {str(e)}")
        
        return "", ""

    def save_to_cache(self, cache_key: str, raw_markdown: str, cleaned_markdown: str):
        """Saves generated raw and cleaned Markdown texts to the content cache."""
        if not cache_key:
            return

        raw_path = os.path.join(self.cache_dir, f"{cache_key}_raw.md")
        clean_path = os.path.join(self.cache_dir, f"{cache_key}_clean.md")

        try:
            with open(raw_path, "w", encoding="utf-8") as f:
                f.write(raw_markdown)
            with open(clean_path, "w", encoding="utf-8") as f:
                f.write(cleaned_markdown)
            logger.info(f"Cached document successfully under key: {cache_key}")
        except Exception as e:
            logger.error(f"Failed to save document to cache: {str(e)}")

    def get_cache_stats(self) -> tuple[int, str]:
        """Calculates cache registry metrics (file count, total size in human format)."""
        if not os.path.exists(self.cache_dir):
            return 0, "0.0 KB"

        files = [f for f in os.listdir(self.cache_dir) if f.endswith(".md")]
        count = len(files) // 2  # Each document occupies 2 files (raw & clean)

        total_bytes = 0
        for f in os.listdir(self.cache_dir):
            path = os.path.join(self.cache_dir, f)
            if os.path.isfile(path):
                total_bytes += os.path.getsize(path)

        # Convert to readable format
        if total_bytes < 1024:
            size_str = f"{total_bytes} B"
        elif total_bytes < 1024 * 1024:
            size_str = f"{total_bytes / 1024:.1f} KB"
        else:
            size_str = f"{total_bytes / (1024 * 1024):.1f} MB"

        return count, size_str

    def clear_cache(self) -> bool:
        """Purges all files stored in the caching directory."""
        if not os.path.exists(self.cache_dir):
            return True
        try:
            for item in os.listdir(self.cache_dir):
                path = os.path.join(self.cache_dir, item)
                if os.path.isfile(path):
                    os.remove(path)
                elif os.path.isdir(path):
                    shutil.rmtree(path)
            logger.info("Content cache cleared successfully.")
            return True
        except Exception as e:
            logger.error(f"Failed to clear content cache: {str(e)}")
            return False
