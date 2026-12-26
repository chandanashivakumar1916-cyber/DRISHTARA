"""Explainable, rule-based Message & Link Detection Engine.

Design principles:
- NEVER guarantee that a message or link is safe.
- NEVER fetch, open, resolve, or download from submitted URLs (zero SSRF risk).
- NEVER fabricate external threat-intelligence or reputation results.
- Always explain WHY an indicator triggered.
"""
import ipaddress
import re
from urllib.parse import urlparse
from app.core.config import Settings
from app.schemas import IndicatorMatch, LinkCheckResponse, MessageCheckResponse

DISCLAIMER = (
    "DRISHTARA provides rule-based risk indicators to assist your judgment. "
    "It cannot guarantee that any message, sender, or website is safe or fraudulent. "
    "When in doubt, verify independently through official apps, websites, or phone numbers."
)

PRIVACY_NOTE = (
    "Privacy-first: Submitted message text and URLs are analysed in memory and are "
    "NOT stored in the database by default."
)

LABEL_DISPLAY = {
    "no_obvious_warning_signs": "No obvious warning signs detected",
    "needs_verification": "Needs verification",
    "suspicious_patterns_detected": "Suspicious patterns detected",
}

URL_EXTRACT_RE = re.compile(
    r"(?:https?://|www\.)[^\s<>\"'\)\]]+",
    re.IGNORECASE,
)

SHORTENER_DOMAINS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd",
    "buff.ly", "cutt.ly", "shorturl.at", "rb.gy", "tiny.cc", "rebrand.ly",
}

RISKY_TLDS = {
    ".xyz", ".top", ".click", ".tk", ".ml", ".ga", ".cf", ".gq",
    ".zip", ".mov", ".loan", ".work", ".rest", ".support", ".icu",
}

SENSITIVE_KEYWORDS_IN_URL = (
    "login", "signin", "verify", "verification", "kyc", "otp", "update",
    "refund", "reward", "claim", "unlock", "suspend", "secure-bank",
    "netbanking", "upi", "gift", "prize", "apk", "download",
)

BRAND_KEYWORDS = (
    ("sbi", {"sbi.co.in", "onlinesbi.sbi", "onlinesbi.com"}),
    ("hdfc", {"hdfcbank.com"}),
    ("icici", {"icicibank.com"}),
    ("axis", {"axisbank.com"}),
    ("paytm", {"paytm.com"}),
    ("phonepe", {"phonepe.com"}),
    ("gpay", {"pay.google.com", "google.com"}),
    ("uidai", {"uidai.gov.in"}),
    ("incometax", {"incometax.gov.in"}),
    ("irctc", {"irctc.co.in"}),
    ("indiapost", {"indiapost.gov.in"}),
    ("cybercrime", {"cybercrime.gov.in"}),
    ("sancharsaathi", {"sancharsaathi.gov.in"}),
    ("amazon", {"amazon.in", "amazon.com"}),
    ("flipkart", {"flipkart.com"}),
    ("whatsapp", {"whatsapp.com", "web.whatsapp.com", "wa.me"}),
)

MESSAGE_RULES: list[tuple[str, str, str, str, str]] = [
    (
        "SENSITIVE_SECRET_REQUEST",
        "Requests OTP, PIN, or credentials",
        "high",
        r"\b(otp|one[\s-]?time[\s-]?password|upi[\s-]?pin|atm[\s-]?pin|cvv|mpin|card[\s-]?number|password|seed[\s-]?phrase|recovery[\s-]?phrase)\b",
        "Legitimate banks, UPI apps, government offices, and delivery companies do not ask you to share OTPs, PINs, CVVs, or passwords over message or phone.",
    ),
    (
        "REMOTE_ACCESS_OR_APK",
        "Mentions remote-access app or APK install",
        "high",
        r"\b(anydesk|teamviewer|quicksupport|rustdesk|screen[\s-]?share|download\s+(?:the\s+)?apk|install\s+(?:this\s+)?app|support\.apk|\.apk\b)",
        "Fraudsters often ask victims to install screen-sharing tools or unknown APK files to take control of phones and capture OTPs or banking details.",
    ),
    (
        "THREAT_OR_COERCION",
        "Threatening or coercive language",
        "high",
        r"\b(arrest\s+warrant|digital\s+arrest|legal\s+action|police\s+case|fir\s+filed|customs\s+seized|account\s+(?:will\s+be\s+)?(?:blocked|suspended|frozen|closed)|sim\s+(?:will\s+be\s+)?deactivated|electricity\s+(?:will\s+be\s+)?disconnected|power\s+cut\s+tonight)\b",
        "Scammers create fear of arrest, fines, or sudden service disconnection to stop you from pausing and checking with the real organisation.",
    ),
    (
        "URGENCY_PRESSURE",
        "Unusual urgency or countdown",
        "medium",
        r"\b(urgent|immediately|right\s+now|within\s+\d+\s*(?:min|minute|hour|hr)|last\s+chance|final\s+warning|expire[sd]?\s+today|act\s+fast|limited\s+time)\b",
        "High urgency is a classic social-engineering tactic meant to rush you before you can verify the claim independently.",
    ),
    (
        "PAYMENT_OR_QR_TRAP",
        "Suspicious payment, fee, or QR request",
        "medium",
        r"\b(scan\s+(?:this\s+)?qr\s+to\s+receive|processing\s+fee|registration\s+fee|advance\s+payment|security\s+deposit|pay\s+now\s+to\s+claim|transfer\s+to\s+verify|gift\s+card|crypto(?:currency)?\s+transfer|upi\s+collect)\b",
        "Remember: you never need to enter your UPI PIN or scan a QR code to *receive* money, and legitimate prizes/jobs do not demand upfront fees.",
    ),
    (
        "IMPERSONATION_CUES",
        "Potential bank, KYC, or government impersonation",
        "medium",
        r"\b(kyc\s+(?:update|pending|expired|verification)|pan\s+(?:update|blocked)|aadhaar\s+(?:update|suspended)|dear\s+customer|reserve\s+bank|rbi\s+notice|trai\s+notice|income\s+tax\s+refund|courier\s+on\s+hold|india\s+post\s+parcel)\b",
        "Messages claiming to be from banks, KYC teams, tax offices, TRAI, or couriers are commonly forged. Verify only inside the official app or website you open yourself.",
    ),
    (
        "UNREALISTIC_REWARD_OR_JOB",
        "Unrealistic reward, return, or easy-money offer",
        "medium",
        r"\b(won\s+(?:a\s+)?(?:lottery|prize|jackpot|crore|lakh|iphone)|guaranteed\s+(?:return|profit|income)|double\s+your\s+money|daily\s+(?:earning|income)\s+(?:rs\.?|inr|₹)?\s*\d|part[\s-]?time\s+job.{0,30}(?:like|subscribe|review|task)|telegram\s+task|whatsapp\s+task)\b",
        "Offers promising guaranteed investment returns, unexpected prizes, or high pay for simple liking/review tasks are frequent fraud lures.",
    ),
    (
        "MOVE_OFF_PLATFORM",
        "Pushes conversation to private messaging app",
        "low",
        r"\b(whatsapp\s+me\s+on|contact\s+on\s+telegram|dm\s+for\s+details|t\.me/)\b",
        "Fraudsters often move conversations to encrypted personal chats where platform protections and audit trails are weaker.",
    ),
]


def _classify_indicators(indicators: list[IndicatorMatch]) -> str:
    high_count = sum(1 for i in indicators if i.severity == "high")
    med_count = sum(1 for i in indicators if i.severity == "medium")
    if high_count >= 1 or med_count >= 2:
        return "suspicious_patterns_detected"
    if med_count == 1 or len(indicators) >= 1:
        return "needs_verification"
    return "no_obvious_warning_signs"


def _is_ip_host(hostname: str) -> bool:
    try:
        ipaddress.ip_address(hostname.strip("[]"))
        return True
    except ValueError:
        return False


def _domain_matches_official(hostname: str, official_domains: set[str]) -> bool:
    host = hostname.lower().rstrip(".")
    for official in official_domains:
        if host == official or host.endswith("." + official):
            return True
    return False


def analyse_url_static(raw_url: str, settings: Settings) -> LinkCheckResponse:
    """Perform safe, purely static URL structure inspection (NO network requests)."""
    cleaned = raw_url.strip()
    indicators: list[IndicatorMatch] = []

    lowered = cleaned.lower()
    if lowered.startswith(("javascript:", "data:", "vbscript:", "file:")):
        indicators.append(
            IndicatorMatch(
                code="DANGEROUS_SCHEME",
                title="Unsafe link scheme detected",
                severity="high",
                explanation="This link uses a non-web scheme that can trigger local actions or malicious scripts instead of opening a normal website.",
                matched_hint=lowered.split(":", 1)[0] + ":",
            )
        )
        label = _classify_indicators(indicators)
        return _build_link_response(cleaned, lowered.split(":", 1)[0], None, indicators, label, settings)

    # Prepend scheme only for parsing if the user pasted a bare domain like example.com/login
    to_parse = cleaned if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", cleaned) else f"http://{cleaned}"
    parsed = urlparse(to_parse)
    scheme = parsed.scheme.lower() if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", cleaned) else None
    hostname = (parsed.hostname or "").lower().rstrip(".")
    path_and_query = f"{parsed.path or ''}?{parsed.query or ''}".lower()

    if not hostname:
        indicators.append(
            IndicatorMatch(
                code="INVALID_URL_STRUCTURE",
                title="Malformed or incomplete URL",
                severity="medium",
                explanation="The submitted link does not contain a valid domain name structure. Do not trust or open broken links sent unexpectedly.",
            )
        )
        label = _classify_indicators(indicators)
        return _build_link_response(cleaned, scheme, None, indicators, label, settings)

    # 1. Plain HTTP
    if scheme == "http":
        indicators.append(
            IndicatorMatch(
                code="INSECURE_HTTP",
                title="Unencrypted HTTP link",
                severity="low",
                explanation="This link uses http:// rather than https://. Never enter passwords, OTPs, or payment details on an unencrypted page.",
            )
        )

    # 2. Embedded @ credentials trick
    if "@" in parsed.netloc:
        indicators.append(
            IndicatorMatch(
                code="EMBEDDED_CREDENTIALS",
                title="Contains '@' symbol in address",
                severity="high",
                explanation="Links containing '@' before the domain can disguise the true destination website so users see a trusted name first.",
            )
        )

    # 3. Direct IP address host
    if _is_ip_host(hostname):
        indicators.append(
            IndicatorMatch(
                code="IP_ADDRESS_HOST",
                title="Uses raw IP address instead of domain name",
                severity="high",
                explanation="Legitimate banks, shops, and government portals rarely send links pointing to raw numeric IP addresses.",
                matched_hint=hostname,
            )
        )

    # 4. Punycode / non-ASCII homograph check
    if "xn--" in hostname or any(ord(ch) > 127 for ch in hostname):
        indicators.append(
            IndicatorMatch(
                code="PUNYCODE_OR_IDN",
                title="Internationalised / lookalike characters in domain",
                severity="high",
                explanation="Punycode (xn--) or non-ASCII characters can imitate well-known brand names using visually similar letters.",
                matched_hint=hostname,
            )
        )

    # 5. URL shortener
    if hostname in SHORTENER_DOMAINS or any(hostname.endswith("." + s) for s in SHORTENER_DOMAINS):
        indicators.append(
            IndicatorMatch(
                code="URL_SHORTENER",
                title="Shortened link hides real destination",
                severity="medium",
                explanation="Shortened URLs conceal where the link actually goes. Avoid clicking shortened links from unexpected messages.",
                matched_hint=hostname,
            )
        )

    # 6. Risky TLD
    for tld in RISKY_TLDS:
        if hostname.endswith(tld):
            indicators.append(
                IndicatorMatch(
                    code="RISKY_TLD",
                    title=f"Uncommon top-level domain ({tld})",
                    severity="medium",
                    explanation=f"The {tld} domain ending is frequently used in low-cost phishing campaigns. Verify the official website independently.",
                    matched_hint=tld,
                )
            )
            break

    # 7. Brand impersonation check
    for brand, official_domains in BRAND_KEYWORDS:
        if brand in hostname and not _domain_matches_official(hostname, official_domains):
            indicators.append(
                IndicatorMatch(
                    code="POTENTIAL_BRAND_IMPERSONATION",
                    title=f"Possible '{brand.upper()}' lookalike domain",
                    severity="high",
                    explanation=(
                        f"The domain '{hostname}' contains '{brand}', but does not match the known official domain(s) "
                        f"({', '.join(sorted(official_domains))})."
                    ),
                    matched_hint=hostname,
                )
            )
            break

    # 8. Deep subdomain nesting
    labels = [lbl for lbl in hostname.split(".") if lbl]
    if len(labels) >= 5 and not _is_ip_host(hostname):
        indicators.append(
            IndicatorMatch(
                code="DEEP_SUBDOMAINS",
                title="Excessive number of subdomains",
                severity="medium",
                explanation="Phishing links often stack many subdomains to push the real registered domain out of view on mobile screens.",
                matched_hint=hostname,
            )
        )

    # 9. Many hyphens in domain
    if hostname.count("-") >= 3:
        indicators.append(
            IndicatorMatch(
                code="HYPHEN_HEAVY_DOMAIN",
                title="Multiple hyphens in domain name",
                severity="low",
                explanation="Domains packed with hyphens (e.g., bank-kyc-verify-now.example) are commonly used to mimic trusted services.",
                matched_hint=hostname,
            )
        )

    # 10. Non-standard port
    try:
        port = parsed.port
    except ValueError:
        port = None
        indicators.append(
            IndicatorMatch(
                code="INVALID_PORT",
                title="Unusual port specification",
                severity="medium",
                explanation="The URL contains an invalid port number.",
            )
        )
    if port and port not in (80, 443):
        indicators.append(
            IndicatorMatch(
                code="NON_STANDARD_PORT",
                title=f"Uses non-standard port ({port})",
                severity="medium",
                explanation="Everyday public websites normally use standard web ports (80 or 443).",
                matched_hint=str(port),
            )
        )

    # 11. Suspicious path/query keywords
    matched_kw = [kw for kw in SENSITIVE_KEYWORDS_IN_URL if kw in path_and_query]
    if matched_kw:
        severity = "high" if any(k in ("apk", "kyc", "otp") for k in matched_kw) else "low"
        indicators.append(
            IndicatorMatch(
                code="SENSITIVE_PATH_KEYWORDS",
                title="Sensitive action keywords in link path",
                severity=severity,
                explanation=(
                    "The path or query mentions sensitive actions (such as verification, login, KYC, refund, or APK download). "
                    "Navigate to the official app/site manually instead of using this link."
                ),
                matched_hint=", ".join(matched_kw[:4]),
            )
        )

    # 12. Excessive URL length
    if len(cleaned) > 150:
        indicators.append(
            IndicatorMatch(
                code="EXCESSIVE_LENGTH",
                title="Unusually long URL",
                severity="low",
                explanation="Very long URLs are sometimes used to hide the true destination or pack tracking/redirect tokens.",
            )
        )

    label = _classify_indicators(indicators)
    return _build_link_response(cleaned, scheme, hostname, indicators, label, settings)


def _build_link_response(
    normalized_input: str,
    scheme: str | None,
    hostname: str | None,
    indicators: list[IndicatorMatch],
    label: str,
    settings: Settings,
) -> LinkCheckResponse:
    rep_info = settings.integration_status["url_reputation"]
    if label == "suspicious_patterns_detected":
        summary = "One or more high-risk or multiple medium-risk URL patterns were detected. Do not open this link or enter sensitive details."
    elif label == "needs_verification":
        summary = "Some characteristics of this link warrant caution. Verify the website independently before visiting or signing in."
    else:
        summary = "No obvious structural warning signs were detected by local rules. Still verify unfamiliar senders before opening links."

    precautions = [
        "Do not enter passwords, OTPs, UPI PINs, or card details after following an unsolicited link.",
        "Open official banks, shopping sites, and government portals directly via their verified app or by typing the address yourself.",
        "Never install APK files or remote-support apps downloaded from a link.",
    ]

    return LinkCheckResponse(
        normalized_input=normalized_input,
        scheme=scheme,
        hostname=hostname,
        assessment_label=label,  # type: ignore[arg-type]
        display_label=LABEL_DISPLAY[label],
        summary=summary,
        disclaimer=DISCLAIMER,
        indicators=indicators,
        recommended_precautions=precautions,
        reputation_status={
            "provider_configured": rep_info["configured"],
            "mode": rep_info["mode"],
            "note": (
                "No external URL reputation API is configured yet. "
                "Result is based solely on local static URL inspection (the link was NOT opened or fetched)."
                if not rep_info["configured"]
                else f"Provider configured: {rep_info['provider']}"
            ),
        },
        analysis_mode=str(rep_info["mode"]),
        fetched_remotely=False,
    )


def analyse_message(message_text: str, channel: str, settings: Settings) -> MessageCheckResponse:
    """Analyse suspicious message text in memory without persisting it."""
    indicators: list[IndicatorMatch] = []

    for code, title, severity, pattern, explanation in MESSAGE_RULES:
        match = re.search(pattern, message_text, flags=re.IGNORECASE)
        if match:
            snippet = match.group(0)[:60]
            indicators.append(
                IndicatorMatch(
                    code=code,
                    title=title,
                    severity=severity,  # type: ignore[arg-type]
                    explanation=explanation,
                    matched_hint=snippet,
                )
            )

    # Extract URLs and inspect them statically (NEVER fetch)
    raw_urls = list(dict.fromkeys(URL_EXTRACT_RE.findall(message_text)))[:5]
    url_results = []
    for raw_url in raw_urls:
        # Strip trailing sentence punctuation
        trimmed = raw_url.rstrip(".,;:!?")
        res = analyse_url_static(trimmed, settings)
        url_results.append(
            {
                "url": trimmed,
                "assessment_label": res.assessment_label,
                "display_label": res.display_label,
                "indicator_count": len(res.indicators),
            }
        )
        if res.assessment_label == "suspicious_patterns_detected":
            indicators.append(
                IndicatorMatch(
                    code="SUSPICIOUS_EMBEDDED_LINK",
                    title="Contains a suspicious link",
                    severity="high",
                    explanation="A link inside this message triggered high-risk URL pattern checks. Do not click or tap it.",
                    matched_hint=trimmed[:80],
                )
            )
        elif res.assessment_label == "needs_verification":
            indicators.append(
                IndicatorMatch(
                    code="CAUTION_EMBEDDED_LINK",
                    title="Contains a link needing verification",
                    severity="medium",
                    explanation="A link inside this message has characteristics (such as shortening or unusual domain traits) that need verification.",
                    matched_hint=trimmed[:80],
                )
            )

    # Simple formatting cues (all-caps shouting)
    letters = [c for c in message_text if c.isalpha()]
    if len(letters) >= 30 and (sum(1 for c in letters if c.isupper()) / len(letters)) > 0.65:
        indicators.append(
            IndicatorMatch(
                code="EXCESSIVE_CAPS",
                title="Excessive capital letters",
                severity="low",
                explanation="Heavy use of ALL-CAPS is sometimes used to create panic or grab attention in spam and scam messages.",
            )
        )

    label = _classify_indicators(indicators)
    if label == "suspicious_patterns_detected":
        summary = (
            f"Multiple or high-risk warning signs were detected in this {channel.replace('_', ' ')} message. "
            "Pause before replying, clicking any link, or sending money."
        )
        next_steps = [
            "Do NOT reply, call back numbers in the message, or click embedded links.",
            "If the message claims to be from your bank or a known service, contact them using the official app or number on the back of your card.",
            "If money was already lost in India, contact your bank immediately and call 1930 / visit cybercrime.gov.in.",
            "You can log this as a private incident in your DRISHTARA account to track evidence and timeline.",
        ]
    elif label == "needs_verification":
        summary = (
            "Some warning signs were found that deserve independent verification before you act on this message."
        )
        next_steps = [
            "Verify the sender's identity through a separate, official channel.",
            "Avoid sharing personal details, OTPs, or upfront payments until verified.",
            "If you suspect fraud communication, consider reporting it via Sanchar Saathi / CHAKSHU.",
        ]
    else:
        summary = (
            "No obvious rule-based warning signs were detected. Because scammers constantly change wording, "
            "always verify unexpected requests independently."
        )
        next_steps = [
            "Confirm unexpected requests using a trusted phone number or official app.",
            "Stay cautious of follow-up messages asking for money, OTPs, or remote access.",
        ]

    precautions = [
        "Never share OTPs, UPI PINs, ATM PINs, CVVs, or passwords with anyone.",
        "Never scan a QR code or approve a collect request to receive a payment or refund.",
        "Be wary of time pressure, fear of arrest, or offers that sound too good to be true.",
    ]

    return MessageCheckResponse(
        assessment_label=label,  # type: ignore[arg-type]
        display_label=LABEL_DISPLAY[label],
        summary=summary,
        disclaimer=DISCLAIMER,
        indicators=indicators,
        extracted_urls_checked=url_results,
        recommended_precautions=precautions,
        suggested_next_steps=next_steps,
        privacy_note=PRIVACY_NOTE,
        analysis_mode="local_rules_only",
    )
