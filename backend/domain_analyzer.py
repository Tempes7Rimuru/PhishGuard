import json
from pathlib import Path
from urllib.parse import urlsplit
from difflib import SequenceMatcher
import tldextract
import csv
import ipaddress

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DOMAINS_FILE = PROJECT_ROOT/ "data"/ "known_domains.json"
TRANCO_FILE = PROJECT_ROOT/ "data"/ "tranco_domains.csv"
LOOKALIKE_MAP = str.maketrans({
    "0": "o",
    "1": "l",
    "3": "e",
    "5": "s",
    "8": "b"
})
def load_known_domain():
    with open(DOMAINS_FILE, "r", encoding= "utf-8") as file:
        return json.load(file)
def extract_domain_name(url):
    hostname = urlsplit(url).hostname
    if not hostname:
        raise ValueError("Invalid URL")
    extracted = tldextract.extract(hostname)
    if not extracted.domain or not extracted.suffix:
        raise ValueError("Unable to extract registered domain")
    return extracted.domain.lower()
def detect_typosquatting(domain_name):
    known_domains = load_known_domain()

    normalized_name = domain_name.translate(LOOKALIKE_MAP)
    matches = []
    for brand, official_domain in known_domains.items():
        if domain_name == brand:
            continue
        similarity = SequenceMatcher(
            None, normalized_name, brand
        ).ratio()
        if similarity >= 0.80:
            matches.append({
                "possible_brand" : brand,
                "official_domain": official_domain,
                "similarity": round(similarity, 2)
            })
    return matches
def detect_brand_in_subdomain(url):
    hostname = urlsplit(url).hostname
    if not hostname:
        return []
    extracted = tldextract.extract(hostname)
    subdomain = extracted.subdomain.lower()
    normalized_labels = []
    for label in subdomain.split("."):
        parts = label.split("-")

        for part in parts:
            normalized_labels.append(
                part.translate(LOOKALIKE_MAP)
            )
    if not subdomain:
        return []
    
    known_domains = load_known_domain()
    matches = []
    for brand, official_domain in known_domains.items():
        if brand in normalized_labels:
            matches.append({
            "possible_brand": brand,
            "official_domain": official_domain,
            "detected_in": "subdomain"    
            })
    return matches
def load_tranco_domains():
    collection = set()
    with open(TRANCO_FILE, "r" ,encoding= "utf-8") as f:
        reader = csv.reader(f)
        for rank,domain in reader:
            collection.add(domain)
    return collection
def filter_candidates(domain_name, tranco_domains):
    candidates = []
    normalized_name = domain_name.translate(LOOKALIKE_MAP)
    for candidate in tranco_domains:
        candidate_name = candidate.split(".")[0].lower()
        if candidate_name == normalized_name.lower():
            continue
        if abs(len(candidate_name) - len(normalized_name)) <= 2:
            similarity  = SequenceMatcher(None, normalized_name, candidate_name).ratio()
            if similarity >= .8:
                candidates.append((candidate, similarity))
    candidates.sort(key=lambda item: (item[1], item[0].endswith(".com")), reverse=True)
    
    return candidates
def detect_tranco_lookalikes(registered_domain, tranco_domains):
    submitted_name = tldextract.extract(registered_domain).domain.lower()
    candidates = filter_candidates(submitted_name, tranco_domains)
    return[
        {
            "domain": domain,
            "similarity": round(similarity,2)
        }
        for domain,similarity in candidates
        if domain.lower() != registered_domain.lower()
        ][:10]
def extract_registered_domain(url):
    hostname = urlsplit(url).hostname
    if not hostname:
        raise ValueError("Invalid URL")
    extracted = tldextract.extract(hostname)
    if not extracted.domain or not extracted.suffix:
        raise ValueError("Unable to extract registered domain")
    return f"{extracted.domain}.{extracted.suffix}".lower()



def analyze_domain_lookalikes(url,tranco_domains):
    hostname = urlsplit(url).hostname
    try:
        ipaddress.ip_address(hostname)
        return {
            "typosquatting": [],
            "brand_in_subdomain": [],
            "tranco_lookalikes": []
        }
    except ValueError:
        pass
    domain_name = extract_domain_name(url)
    registered_domain = extract_registered_domain(url)
    

    return{
        "typosquatting": detect_typosquatting(domain_name),
        "brand_in_subdomain": detect_brand_in_subdomain(url),
        "tranco_lookalikes": detect_tranco_lookalikes(
            registered_domain, tranco_domains
        )
        }