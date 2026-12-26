"""Comprehensive API, detection engine, and security/IDOR tests for DRISHTARA."""
from io import BytesIO
from app.core.security import hash_password, verify_password


def _register(client, email: str, name: str = "Test User", password: str = "StrongPass!2026"):
    res = client.post(
        "/api/v1/auth/register",
        json={"email": email, "full_name": name, "password": password, "preferred_language": "en"},
    )
    assert res.status_code == 201, res.text
    data = res.json()
    return data["user"], data["csrf_token"]


def test_health_and_honest_integration_status(test_env):
    client, _, _ = test_env
    res = client.get("/api/v1/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["app_name"] == "DRISHTARA"
    assert body["integrations"]["phone_reputation"]["mode"] == "deferred_no_verified_provider"
    assert body["integrations"]["url_reputation"]["mode"] == "local_rules_only"


def test_security_headers_present(test_env):
    client, _, _ = test_env
    res = client.get("/api/v1/health")
    assert res.headers.get("X-Content-Type-Options") == "nosniff"
    assert res.headers.get("X-Frame-Options") == "DENY"
    assert "Referrer-Policy" in res.headers


def test_argon2id_password_hashing():
    hashed = hash_password("MySecurePass#99")
    assert hashed.startswith("$argon2id$")
    assert hashed != "MySecurePass#99"
    assert verify_password("MySecurePass#99", hashed) is True
    assert verify_password("WrongPassword", hashed) is False


def test_message_checker_detects_scam_and_preserves_privacy(test_env):
    client, _, _ = test_env
    res = client.post(
        "/api/v1/check/message",
        json={
            "channel": "sms",
            "message_text": "URGENT! Your SBI KYC is expired. Share OTP immediately to avoid account blocked: http://sbi-kyc-update.xyz/login",
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert data["assessment_label"] == "suspicious_patterns_detected"
    codes = {i["code"] for i in data["indicators"]}
    assert "SENSITIVE_SECRET_REQUEST" in codes
    assert "URGENCY_PRESSURE" in codes
    assert "SUSPICIOUS_EMBEDDED_LINK" in codes
    assert "NOT stored" in data["privacy_note"]


def test_message_checker_no_obvious_warning_signs(test_env):
    client, _, _ = test_env
    res = client.post(
        "/api/v1/check/message",
        json={"channel": "whatsapp", "message_text": "Hi, are we still meeting at 4 pm near the library?"},
    )
    assert res.status_code == 200
    assert res.json()["assessment_label"] == "no_obvious_warning_signs"


def test_link_checker_static_analysis_never_fetches(test_env):
    client, _, _ = test_env

    bad = client.post("/api/v1/check/link", json={"url": "http://192.168.1.55/paytm-kyc/login.apk"})
    assert bad.status_code == 200
    bdata = bad.json()
    assert bdata["fetched_remotely"] is False
    assert bdata["assessment_label"] == "suspicious_patterns_detected"
    assert bdata["reputation_status"]["provider_configured"] is False

    scheme = client.post("/api/v1/check/link", json={"url": "javascript:alert(1)"})
    assert scheme.status_code == 200
    assert scheme.json()["assessment_label"] == "suspicious_patterns_detected"

    lookalike = client.post("/api/v1/check/link", json={"url": "https://hdfc-verify-refund.xyz/otp"})
    assert lookalike.status_code == 200
    codes = {i["code"] for i in lookalike.json()["indicators"]}
    assert "POTENTIAL_BRAND_IMPERSONATION" in codes
    assert "RISKY_TLD" in codes

    official = client.post("/api/v1/check/link", json={"url": "https://cybercrime.gov.in/"})
    assert official.status_code == 200
    assert official.json()["assessment_label"] == "no_obvious_warning_signs"


def test_guidance_endpoints_include_indian_resources(test_env):
    client, _, _ = test_env
    assert client.get("/api/v1/guidance/verify-before-you-pay").status_code == 200
    assert client.get("/api/v1/guidance/response-guides").status_code == 200
    rep = client.get("/api/v1/guidance/reporting-centre")
    assert rep.status_code == 200
    body = rep.json()
    assert body["region"] == "India"
    urls = {r["url"] for r in body["resources"]}
    assert "https://cybercrime.gov.in/" in urls
    assert "https://www.sancharsaathi.gov.in/" in urls
    assert any(r["phone"] == "1930" for r in body["resources"])


def test_guest_blocked_from_private_endpoints(test_env):
    client, _, _ = test_env
    # Safe session check returns 200 with authenticated=False (no spurious 401 for guests)
    sess = client.get("/api/v1/auth/session")
    assert sess.status_code == 200
    assert sess.json() == {"authenticated": False, "user": None, "csrf_token": None}

    # Protected /auth/me and all private endpoints still strictly return 401
    assert client.get("/api/v1/auth/me").status_code == 401
    assert client.get("/api/v1/dashboard/summary").status_code == 401
    assert client.get("/api/v1/incidents").status_code == 401
    assert client.get("/api/v1/evidence").status_code == 401
    assert client.get("/api/v1/timeline").status_code == 401


def test_auth_csrf_incident_evidence_and_idor_protection(test_env):
    client, _, _ = test_env

    # Register User A
    user_a, csrf_a = _register(client, "alice@example.com", "Alice")
    assert user_a["role"] == "individual"

    # Missing CSRF rejected on state-changing request
    no_csrf = client.post(
        "/api/v1/incidents",
        json={
            "title": "Blocked without CSRF",
            "category": "phishing",
            "description": "Should fail CSRF check.",
        },
    )
    assert no_csrf.status_code == 403

    # Create incident with valid CSRF
    inc_res = client.post(
        "/api/v1/incidents",
        headers={"X-CSRF-Token": csrf_a},
        json={
            "title": "Suspicious UPI refund call",
            "category": "upi_payment_scam",
            "platform": "PhonePe",
            "description": "Caller asked me to scan a QR code to receive Rs 2500 refund.",
            "amount_inr": 2500,
        },
    )
    assert inc_res.status_code == 201, inc_res.text
    inc = inc_res.json()
    inc_id = inc["id"]
    assert len(inc["events"]) == 1
    assert inc["events"][0]["is_auto_generated"] is True

    # Status update automatically appends timeline event
    upd = client.patch(
        f"/api/v1/incidents/{inc_id}",
        headers={"X-CSRF-Token": csrf_a},
        json={"status": "reported", "acknowledgement_ref": "ACK-1930-001"},
    )
    assert upd.status_code == 200
    assert upd.json()["status"] == "reported"
    assert len(upd.json()["events"]) == 2

    # Upload allowed evidence file (TXT)
    upload = client.post(
        f"/api/v1/incidents/{inc_id}/evidence/upload",
        headers={"X-CSRF-Token": csrf_a},
        files={"file": ("notes.txt", BytesIO(b"Call received at 14:30 IST"), "text/plain")},
        data={"evidence_type": "text_message", "description": "Summary of call"},
    )
    assert upload.status_code == 201, upload.text
    ev_id = upload.json()["id"]
    assert upload.json()["scan_status"] == "unchecked_local_dev"
    assert len(upload.json()["sha256_hash"]) == 64

    # Reject disallowed executable extension
    bad_file = client.post(
        f"/api/v1/incidents/{inc_id}/evidence/upload",
        headers={"X-CSRF-Token": csrf_a},
        files={"file": ("malware.exe", BytesIO(b"MZ1234"), "application/octet-stream")},
        data={"evidence_type": "screenshot"},
    )
    assert bad_file.status_code == 400

    # Reject disallowed HTML upload (prevents stored XSS)
    bad_html = client.post(
        f"/api/v1/incidents/{inc_id}/evidence/upload",
        headers={"X-CSRF-Token": csrf_a},
        files={"file": ("evil.html", BytesIO(b"<script>alert(1)</script>"), "text/html")},
        data={"evidence_type": "screenshot"},
    )
    assert bad_html.status_code == 400

    # Owner can download with nosniff header
    dl = client.get(f"/api/v1/evidence/{ev_id}/download")
    assert dl.status_code == 200
    assert dl.headers.get("X-Content-Type-Options") == "nosniff"
    assert b"Call received" in dl.content

    # Add non-file evidence reference
    ref = client.post(
        f"/api/v1/incidents/{inc_id}/evidence/note",
        headers={"X-CSRF-Token": csrf_a},
        json={
            "evidence_type": "transaction_ref",
            "title": "UPI UTR Number",
            "reference_value": "UTR436012345678",
        },
    )
    assert ref.status_code == 201

    # Logout User A, verify session is revoked
    client.post("/api/v1/auth/logout")
    assert client.get(f"/api/v1/incidents/{inc_id}").status_code == 401

    # Register User B and verify STRICT IDOR isolation
    _, csrf_b = _register(client, "bob@example.com", "Bob")
    assert client.get(f"/api/v1/incidents/{inc_id}").status_code == 404
    assert client.patch(
        f"/api/v1/incidents/{inc_id}",
        headers={"X-CSRF-Token": csrf_b},
        json={"status": "resolved"},
    ).status_code == 404
    assert client.delete(
        f"/api/v1/incidents/{inc_id}",
        headers={"X-CSRF-Token": csrf_b},
    ).status_code == 404
    assert client.get(f"/api/v1/evidence/{ev_id}/download").status_code == 404
    assert client.delete(
        f"/api/v1/evidence/{ev_id}",
        headers={"X-CSRF-Token": csrf_b},
    ).status_code == 404

    # User B dashboard starts completely empty (no fake stats)
    dash_b = client.get("/api/v1/dashboard/summary").json()
    assert dash_b["total_incidents"] == 0
    assert dash_b["is_new_account"] is True

    # User B can permanently delete own account
    del_b = client.delete("/api/v1/auth/me", headers={"X-CSRF-Token": csrf_b})
    assert del_b.status_code == 200
    assert client.get("/api/v1/auth/me").status_code == 401
