def assess_risk (prediction_result, domain_intelligence):
    phishing_probability = prediction_result["phishing_probability"]

    risk_score = round(phishing_probability*100)
    domain_info =domain_intelligence.get("domain_info", {})
    lookalike_info = domain_intelligence.get("lookalike_analysis", {})

    typosquatting = lookalike_info.get("typosquatting", [])
    brand_subdomain = lookalike_info.get("brand_in_subdomain", [])
    domain_age = domain_info.get("domain_age_days")
    reasons = []
    indicators = prediction_result.get("indicators", {})

    if indicators.get("has_ip_address"):
        reasons.append("URL uses an IP address instead of a domain name")

    if domain_age is not None:
        if domain_age <30:
            risk_score += 20
            reasons.append(f"Recently registered domain ({domain_age} days old)")
        elif domain_age < 180:
            risk_score += 10
            reasons.append(f"Relatively new domain ({domain_age} days old)")

    if typosquatting:
        risk_score += 20
        reasons.append("Possible brand typosquatting detected")

    if brand_subdomain:
        risk_score += 20
        reasons.append("Brand name detected in subdomain")

    if typosquatting or brand_subdomain:
        risk_score = max(risk_score, 40)
        reasons.append("Domain intelligence indicates possible brand impersonation")

    risk_score = min(risk_score, 100)
    
    if risk_score >= 70:
        risk_level = "High"
    elif risk_score >= 40:
        risk_level = "Medium"
    else:
        risk_level = "Low"


    if phishing_probability >= 0.7:
        reasons.append(f"High phishing probability detected by ML model ({phishing_probability :.2%})")

    elif phishing_probability >= 0.4:
        reasons.append(f"ML model detected moderate phishing indicators")
    else:
        reasons.append("ML model detected low phishing probability")

    return {
       "risk_score": risk_score,
        "risk_level": risk_level,
        "reasons": reasons
    }