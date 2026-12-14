import streamlit as st
import requests


st.set_page_config(
    page_title = "PhishGuard",
    page_icon = "🛡️",
    layout = "centered"
)

st.title("🛡️ PhishGuard")
st.write("Detect suspicious URLs. Understand why they're flagged.")

url = st.text_input("Enter a URL to scan")
if st.button("Scan URL"):
    if url.strip():
        try:
            response = requests.post(
                "http://127.0.0.1:8000/predict",
                json={"url": url},
                timeout= 30
            )
            if not response.ok:
                st.error(f"Backend error: {response.text}")
                st.stop()
            result = response.json()
        except requests.RequestException as e:
            st.error(f"API request failed: {e}")
            st.stop()

        if result["label"] == "Phishing":
            st.error("⚠️ Phishing URL Detected!")
        else:
           st.success("ML Classification: Legitimate")

        st.metric(
            "Model Confidence",
            f"{result['confidence']* 100:.2f}%"
        )

        risk = result["risk_assessment"]

        st.subheader("Overall Risk Assessment")

        col1, col2 = st.columns(2)

        with col1:
            st.metric("Risk Score", f"{risk['risk_score']}/100")

        with col2:
            st.metric("Risk Level", risk["risk_level"])

        st.write("**Reasons: **")

        for reason in risk["reasons"]:
            st.write(f"• {reason}") 

        indicators = result["indicators"]
        domain = result["domain_intelligence"]
        domain_info = domain["domain_info"]
        lookalikes = domain["lookalike_analysis"]

        st.subheader("URL Analysis")

        col1, col2 = st.columns(2)

        with col1:
            st.metric("URL Length", indicators["url_length"])
            st.metric("Hostname Length", indicators["hostname_length"])

        with col2:
            st.metric("Dots", indicators["dot_count"])
            st.metric("Subdomains", indicators["subdomain_count"])

        st.subheader("Security Indicators")

        if indicators["is_https"]:
            st.success("HTTPS enabled")
        else:
            st.warning("HTTPS not enabled")

        if indicators["has_ip_address"]:
            st.warning("URL has an IP address")
        else:
            st.success("No IP address detected")
        
        if indicators["has_at_symbol"]:
            st.warning("@ symbol detected in URL")
        else:
            st.success("No @ symbol detected")
    

        st.subheader("Domain Intelligence")

        with st.expander("Domain Reputation", expanded=True):
            st.write("**Hostname:**", domain["hostname"])
            st.write("**Registered Domain:**", domain["registered_domain"])
            st.write("**Registrar:**", domain_info.get("registrar", "Unavailable"))
            st.write("**Registration Date:**", domain_info.get("registration_date", "Unavailable"))
            st.write("**Domain Age:**", domain_info.get("domain_age_days", "Unavailable"), "days")

        with st.expander("DNS Records"):
            dns_record = domain["dns_records"]
            if dns_record:
                for record_type,records in domain["dns_records"].items():
                    st.write(f"**{record_type}:**")
                    if records:
                        for record in records:
                            st.code(record)
                    else:
                        st.write("No records found or lookup unavailable.")
            else:
                st.info("DNS lookup skipped or unavailable")

        st.subheader("Lookalike Analysis")

        with st.expander("Typosquatting Detection", expanded = True):
            if lookalikes["typosquatting"]:
                for item in lookalikes["typosquatting"]:
                    st.warning(
                        f"Possible impersonation of: {item['possible_brand']}"
                    )
            else: st.success("No typosquatting detected.")

        with  st.expander("Brand Impersonation"):
            if lookalikes["brand_in_subdomain"]:
                for item in lookalikes["brand_in_subdomain"]:
                    st.warning(
                        f"Brand detected: { item['possible_brand']} "
                        f"(found in {item['detected_in']})"
                    )
            else:
                st.success("No brand impersonation detected.")
        with st.expander("Tranco Lookalike Domains"):
            st.caption(
                        "These are similarity-based candidates, not confirmed phishing domains."
                        )
            if lookalikes["tranco_lookalikes"]:
                for item in lookalikes["tranco_lookalikes"]:

                    st.write(
                        f"**{item['domain']}** - "
                        f"Similarity: {item['similarity']:.2f}"
                    )
                    
            else:
                st.info("No similar domains found")
    else:
        st.warning("Please enter a URL first")