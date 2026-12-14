from urllib.parse import urlsplit
import dns.resolver
import requests
import tldextract
import ipaddress
from datetime import datetime, timezone


def extract_domain(url):
    hostname = urlsplit(url).hostname

    if not hostname:
        raise ValueError("Invalid URL")

    return hostname.removeprefix("www.")



def get_dns_records(domain):
    records = {}
    for record_type in ["A", "AAAA", "MX"]:
        try:
            answer = dns.resolver.resolve(domain, record_type)
        except dns.resolver.NoAnswer:
            records[record_type] = []
        except dns.resolver.NXDOMAIN:
            return {"error" :"Domain does not exist"}
        except dns.resolver.LifetimeTimeout:
            return {"error" : "DNS lookup timed out"}
        except dns.resolver.NoNameservers:
            return {"error" : "DNS server couldn't provide a usable answer"}

        else:
            records[record_type] = [str(item) for item in answer]
    return records

def get_registered_domain(domain):
    sub_domain = tldextract.extract(domain)

    if not sub_domain.domain or not sub_domain.suffix:
        raise ValueError("Unable to extract registered domain")
    
    return f"{sub_domain.domain}.{sub_domain.suffix}"

def get_domain_info(domain):
    registered_domain = get_registered_domain(domain)

    url = f"https://rdap.org/domain/{registered_domain}"

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()

    except requests.exceptions.Timeout:
        return{"error": "RDAP request time out"}
    except requests.exceptions.HTTPError as e:
        return{"error" : f"RDAP HTTP error: {e.response.status_code}"}

    except requests.exceptions.RequestException:
        return {"error": "Unable to retrieve domain information"}

    return data

def extract_domain_info(data):
    registration_date = None
    expiration_date = None
    registrar =  None
    for event in data.get("events", []):
        if event.get("eventAction") == "registration":
            registration_date = event.get("eventDate")

        elif event.get("eventAction") == "expiration":
            expiration_date = event.get("eventDate")

    for entity in data.get("entities", []):
        if "registrar" in entity.get("roles", []):
            vcard = entity.get("vcardArray", [])

            if len(vcard) >1:
                for field in vcard[1]:
                    if len(field) >= 4 and field[0] =="fn":
                        registrar = field[3]

    domain_age = calculate_domain_age(registration_date)

    return {
        "domain" : data.get("ldhName"),
        "registration_date" : registration_date,
        "expiration_date" : expiration_date, 
        "registrar" : registrar,
        "status" : data.get("status", []),
        "domain_age_days" : domain_age
    }

def calculate_domain_age(registration_date):
    if not registration_date:
        return None

    try:
        registered_at = datetime.fromisoformat(
        registration_date.replace("Z", "+00:00")
        )
    except ValueError:
        return None

    current_time = datetime.now(timezone.utc)

    age = current_time - registered_at

    return age.days


def analyze_domain(url):
    hostname = extract_domain(url)

    if is_ip_address(hostname):
        return {
            "hostname": hostname,
            "registered_domain": None,
            "dns_records": None,
            "domain_info": {
                "status": "IP address detected",
                "message": "RDAP domain registration lookup skipped"
            }
        }
    
    registered_domain = get_registered_domain(hostname)
    dns_records = get_dns_records(hostname)
    rdap_data = get_domain_info(registered_domain)

    if "error" in rdap_data:
        domain_info = rdap_data
    else: 
        domain_info =extract_domain_info(rdap_data)

    return {
        "hostname" : hostname,
        "registered_domain": registered_domain,
        "dns_records": dns_records,
        "domain_info": domain_info
    }

def is_ip_address(domain):
    try:
        ipaddress.ip_address(domain)
        return True
    except ValueError:
        return False


