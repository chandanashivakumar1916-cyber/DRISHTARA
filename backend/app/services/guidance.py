"""Structured safety guidance: Verify Before You Pay, Response Guides, Official Reporting."""

VERIFY_BEFORE_YOU_PAY_SCENARIOS = [
    {
        "id": "job_offer",
        "title": "Job Offers & Work-From-Home",
        "summary": "Check recruitment offers carefully before paying any fee or sharing identity documents.",
        "red_flags": [
            "Upfront payment requested for registration, training, laptop, or security deposit.",
            "Interviews conducted exclusively on WhatsApp or Telegram with no official company email.",
            "Daily income promised for liking videos, writing reviews, or completing simple tasks.",
            "Pressure to accept immediately before the slot closes.",
        ],
        "checklist": [
            "Verify the company website, official domain email, and physical address independently.",
            "Search the company name alongside 'scam', 'fake job', or 'review'.",
            "Confirm the recruiter's identity on official company careers pages.",
            "Never pay money to receive a salary, offer letter, or task payout.",
        ],
        "verification_questions": [
            "Did I apply for this role on an official careers site or trusted portal?",
            "Does the email come from the real company domain (not free webmail)?",
            "Am I being asked to pay any fee before joining?",
        ],
    },
    {
        "id": "online_shopping",
        "title": "Online Shopping & Deals",
        "summary": "Inspect unfamiliar stores, social media ads, and heavily discounted offers before paying.",
        "red_flags": [
            "Prices drastically lower than official stores or authorized sellers.",
            "Only UPI transfer, direct bank deposit, or prepaid payment accepted (no Cash on Delivery or buyer protection).",
            "Website recently created with poor grammar, broken policy links, or missing return address.",
            "Seller insists on moving the sale off the marketplace to WhatsApp.",
        ],
        "checklist": [
            "Check the exact domain spelling in the address bar.",
            "Look for a verifiable business address, GST/registration details, and clear refund policy.",
            "Compare the same product price across established marketplaces.",
            "Keep screenshots of the listing, seller profile, and payment confirmation.",
        ],
        "verification_questions": [
            "Have I checked independent reviews outside the seller's own page?",
            "What happens if the item never arrives or is defective?",
            "Am I protected by a payment dispute mechanism?",
        ],
    },
    {
        "id": "investment_trading",
        "title": "Investment & Trading Offers",
        "summary": "Protect yourself from fake trading apps, guaranteed-return schemes, and impersonated advisors.",
        "red_flags": [
            "Guaranteed high or fixed returns with 'zero risk'.",
            "Added to random WhatsApp/Telegram stock-tip groups showing fabricated profit screenshots.",
            "Asked to install a trading APK outside official app stores.",
            "Asked to pay extra 'tax' or 'unlocking fee' to withdraw your own profits.",
        ],
        "checklist": [
            "Verify whether the advisor or broker is registered with SEBI (for Indian securities) via official SEBI directories.",
            "Install trading apps only from Google Play Store / Apple App Store and verify the developer name.",
            "Discuss large investments with a trusted family member or independent registered advisor.",
        ],
        "verification_questions": [
            "Is the entity independently registered with the relevant regulator?",
            "Does the promised return sound far above normal market performance?",
            "Can I withdraw a small amount easily without paying new fees?",
        ],
    },
    {
        "id": "business_opportunity",
        "title": "Business & Franchise Opportunities",
        "summary": "Evaluate partnership, distributorship, and dealership claims before committing funds.",
        "red_flags": [
            "Urgent requirement to transfer token money to lock territory or dealership rights.",
            "No verifiable legal entity details, CIN, or registered office.",
            "Recruiting new members earns more than selling an actual product.",
            "Refusal to share a written agreement for independent review.",
        ],
        "checklist": [
            "Verify business registration details on official government registries.",
            "Speak independently with existing franchisees or partners not chosen by the promoter.",
            "Have a qualified professional review any written contract before paying.",
        ],
        "verification_questions": [
            "Have I verified the company's legal registration independently?",
            "Are costs, risks, and exit terms clearly documented in writing?",
        ],
    },
    {
        "id": "payment_request",
        "title": "Unexpected Payment & UPI Requests",
        "summary": "Pause before approving any UPI collect request, QR scan, or urgent transfer.",
        "red_flags": [
            "Someone claims you must scan a QR code or enter your UPI PIN to *receive* a refund or payment.",
            "A friend or relative messages from a new number asking for urgent money.",
            "Caller claims to have sent money 'by mistake' and rushes you to send it back immediately.",
            "Utility, courier, or bank caller threatens disconnection unless paid right now.",
        ],
        "checklist": [
            "Verify the sender's identity by calling them back on their previously saved number.",
            "Check the recipient name displayed inside your UPI app before entering any PIN.",
            "Check your actual bank statement—never trust payment screenshots alone.",
        ],
        "verification_questions": [
            "Am I trying to receive money? If yes, I do NOT need to enter my UPI PIN.",
            "Did I verify this request independently outside the message?",
        ],
    },
    {
        "id": "online_service",
        "title": "Online Services & Tech Support",
        "summary": "Avoid fake customer care numbers, loan apps, and remote-support impersonators.",
        "red_flags": [
            "Phone number found in a random social media comment or unverified search ad.",
            "Support agent asks you to install AnyDesk, TeamViewer, QuickSupport, or an APK.",
            "Instant loan app demands access to contacts, photos, or upfront processing fees.",
            "Asked to share OTPs to 'cancel' a charge or 'verify' a refund.",
        ],
        "checklist": [
            "Find customer support numbers only inside the official app, verified website, or card back.",
            "Never grant screen-sharing access to an unsolicited caller.",
            "Check the app developer and permissions before installing.",
        ],
        "verification_questions": [
            "Did I get this support number directly from the official app or website?",
            "Is the agent asking for screen access, an OTP, or an upfront transfer?",
        ],
    },
]

RESPONSE_GUIDES = [
    {
        "id": "financial_fraud",
        "title": "Suspected Financial / Bank / UPI Fraud",
        "urgency": "high",
        "summary": "Act quickly. Reporting promptly gives banks and official cybercrime teams the best chance to freeze disputed transfers—though recovery is never guaranteed.",
        "immediate_steps": [
            "Call your bank or payment app's official fraud helpline immediately to block affected accounts, cards, or UPI access.",
            "In India, call the National Financial Cyber Fraud Helpline at 1930 or file a complaint at https://cybercrime.gov.in/ as soon as possible.",
            "Preserve all evidence: transaction ID/UTR, date, time, amount, recipient UPI ID/account, screenshots, and chat/call logs.",
            "Change passwords/PINs for banking, email, and payment apps from a clean, trusted device.",
            "Check if unknown apps (like remote-access tools or APKs) were installed and disconnect the device from the internet if compromised.",
        ],
        "do_not_do": [
            "Do NOT pay any 'recovery agent' or caller claiming they can get your money back for a fee.",
            "Do NOT delete chats, SMS alerts, or transaction receipts before saving them.",
            "Do NOT share OTPs or PINs with anyone calling to 'investigate'.",
        ],
    },
    {
        "id": "online_shopping_fraud",
        "title": "Online Shopping Fraud",
        "urgency": "medium",
        "summary": "Document the transaction, report to the payment provider/marketplace, and file an official complaint if appropriate.",
        "immediate_steps": [
            "Take screenshots of the product listing, seller profile, website URL, order ID, and payment receipt.",
            "Contact the marketplace or payment platform's official support to report the transaction and request dispute assistance.",
            "If you paid via UPI, card, or bank transfer, alert your bank immediately and keep the UTR/reference number.",
            "In India, if money was lost to fraud, report via 1930 or https://cybercrime.gov.in/.",
        ],
        "do_not_do": [
            "Do NOT send additional 'customs', 'delivery', or 'refund verification' payments.",
        ],
    },
    {
        "id": "fake_job_offer",
        "title": "Fake Job Offer or Task Scam",
        "urgency": "medium",
        "summary": "Stop communicating and paying immediately, protect your identity documents, and document all contact details.",
        "immediate_steps": [
            "Stop all payments and block the scammer's numbers/accounts after saving screenshots.",
            "If you transferred money in India, contact your bank and report via 1930 / https://cybercrime.gov.in/.",
            "If you shared Aadhaar/PAN or identity copies, monitor your accounts and keep a record of exactly what was shared.",
            "Report suspicious phone numbers/communications via Sanchar Saathi / CHAKSHU.",
        ],
        "do_not_do": [
            "Do NOT pay 'tax', 'unlock', or 'withdrawal' fees hoping to recover earlier task deposits.",
        ],
    },
    {
        "id": "impersonation",
        "title": "Impersonation (Police, Bank, Relative, or Government)",
        "urgency": "high",
        "summary": "Break contact with the caller/sender and verify independently.",
        "immediate_steps": [
            "Disconnect the call or stop replying—especially to 'digital arrest' or urgent family-emergency threats.",
            "Real police, courts, RBI, TRAI, and banks do NOT conduct arrests or demand bail transfers over video calls.",
            "If a relative/friend was impersonated, call them on their saved trusted number.",
            "Save screenshots, phone numbers, and chat records, and report suspicious communications via Sanchar Saathi / CHAKSHU.",
            "If money was transferred, contact your bank immediately and report via 1930 / https://cybercrime.gov.in/.",
        ],
        "do_not_do": [
            "Do NOT stay isolated on a video call or transfer money to a 'verification account'.",
        ],
    },
    {
        "id": "phishing",
        "title": "Phishing Link or Compromised Login",
        "urgency": "high",
        "summary": "If you clicked a suspicious link or entered credentials, focus on securing your accounts immediately.",
        "immediate_steps": [
            "Change the password of the affected account immediately from a separate trusted device.",
            "Enable two-factor authentication (2FA) using an authenticator app or passkey where available.",
            "Sign out of all active sessions/devices inside your account security settings.",
            "Check email forwarding rules, linked phone numbers, and recent transactions.",
            "If you downloaded an APK or file, do not open it; scan/reset your device if needed.",
        ],
        "do_not_do": [
            "Do NOT reuse the compromised password on any other account.",
        ],
    },
    {
        "id": "suspicious_payment_request",
        "title": "Suspicious Payment or QR Request",
        "urgency": "medium",
        "summary": "Decline the request and report the suspicious sender if you have not paid yet.",
        "immediate_steps": [
            "Decline the UPI collect request and do NOT scan unknown QR codes.",
            "Check your actual bank balance—not a screenshot sent by the other person.",
            "Block and report the sender inside your payment or messaging app.",
            "Report suspected fraudulent calls/SMS via Sanchar Saathi / CHAKSHU.",
        ],
        "do_not_do": [
            "Do NOT enter your UPI PIN to 'receive' money or a refund.",
        ],
    },
]

OFFICIAL_REPORTING_RESOURCES = [
    {
        "id": "cybercrime_portal",
        "name": "National Cyber Crime Reporting Portal",
        "url": "https://cybercrime.gov.in/",
        "phone": None,
        "category": "formal_complaint",
        "best_for": "Filing formal cybercrime complaints in India (including financial fraud, phishing, impersonation, online shopping fraud, and harassment).",
        "notes": "Keep screenshots, UTR/transaction IDs, URLs, and dates ready before submitting. Save your acknowledgement number inside your DRISHTARA incident record.",
    },
    {
        "id": "helpline_1930",
        "name": "National Financial Cyber Fraud Helpline",
        "url": "https://cybercrime.gov.in/",
        "phone": "1930",
        "category": "financial_emergency",
        "best_for": "Immediate reporting of suspected financial cyber fraud (UPI, bank transfer, card, wallet) in India.",
        "notes": "Call 1930 as soon as possible after an unauthorized or fraudulent financial transfer, and also notify your bank directly.",
    },
    {
        "id": "sanchar_saathi",
        "name": "Sanchar Saathi (incl. CHAKSHU)",
        "url": "https://www.sancharsaathi.gov.in/",
        "phone": None,
        "category": "suspicious_communication",
        "best_for": "Reporting suspected fraudulent communications (calls, SMS, WhatsApp) via CHAKSHU, checking mobile connections registered in your name, and managing lost/stolen mobile handsets.",
        "notes": "Use CHAKSHU for suspected fraud communications even when no money was lost. For actual financial fraud loss, use 1930 and cybercrime.gov.in.",
    },
]

REPORTING_DISCLAIMER = (
    "DRISHTARA complements official reporting channels—it does not replace government services, "
    "banks, law enforcement, or legal advice. Always verify official links before entering personal information."
)
