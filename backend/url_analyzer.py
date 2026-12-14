from urllib.parse import urlsplit
import ipaddress

def analyze_url(url):
    if not is_valid_url(url):
        raise ValueError("Invalid URL")
    parsed = urlsplit(url)
    path = parsed.path or "/"
    hostname = parsed.hostname or ""
    is_ip = is_ip_address(hostname)
    normalized_url_length = len(url) + (1 if not parsed.path else 0)
    
    features = {
        "url_length": len(url),
        "hostname_length": len(hostname),
        "path_length": len(parsed.path),
        "query_length": len(parsed.query),
        "dot_count": hostname.count("."),
        "hyphen_count": hostname.count("-"),
        "subdomain_count": 0 if is_ip or not hostname else max(0, len(hostname.split(".")) - 2),
        "has_at_symbol": "@" in url,
        "is_https": parsed.scheme == "https",
        "has_ip_address" : is_ip
    }
    
    return features

def is_ip_address(hostname):
    try:
        ipaddress.ip_address(hostname)
        return True
    except ValueError:
        return False
    
    
def is_valid_url(url):
    if not url:
        return False
    try:
        parsed = urlsplit(url)

        if parsed.scheme not in ("http", "https"):
            return False

        if not parsed.hostname:
            return False
        
        parsed.port
        return True
    
    except ValueError:
        return False

