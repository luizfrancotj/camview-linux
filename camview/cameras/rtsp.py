from urllib.parse import urlparse


def validate_rtsp_url(url: str) -> bool:
    parsed = urlparse(url.strip())
    return parsed.scheme in ("rtsp", "rtsps") and bool(parsed.hostname)
