export function PrivacyPolicyPage() {
  return (
    <div className="card">
      <h1>Privacy Policy</h1>
      <p className="muted">Effective for the DRISHTARA provisional MVP build.</p>
      <h3>1. Data Minimisation</h3>
      <p>
        We collect only the information required to operate your private account (name, email, Argon2id password hash,
        language/theme preferences, and any incidents or evidence you deliberately choose to store).
      </p>
      <h3>2. Message &amp; Link Checkers</h3>
      <p>
        Submitted message text and URLs are analysed in memory by local rule-based checks and are <strong>not stored</strong>{' '}
        in the database by default. Submitted URLs are never opened or fetched by the backend.
      </p>
      <h3>3. Private Incidents &amp; Evidence</h3>
      <p>
        Every incident, timeline event, and uploaded evidence file is strictly scoped to your authenticated account on
        the backend. Evidence is never uploaded to third-party analysis services without your explicit consent.
      </p>
      <h3>4. User-Controlled Deletion</h3>
      <p>
        You may delete individual incidents, evidence items, or your entire account at any time from Settings.
        We never sell personal data, fraud records, or uploaded evidence.
      </p>
    </div>
  );
}

export function TermsPage() {
  return (
    <div className="card">
      <h1>Terms of Use</h1>
      <p className="muted">Working product name DRISHTARA is provisional and not yet trademark-cleared.</p>
      <h3>1. Informational &amp; Assistance Purpose</h3>
      <p>
        DRISHTARA provides rule-based risk indicators, checklists, and incident-organisation tools. It cannot guarantee
        that any message, sender, link, or transaction is safe or fraudulent.
      </p>
      <h3>2. Not a Replacement for Official Authorities</h3>
      <p>
        DRISHTARA complements—and does not replace—banks, payment providers, law enforcement, government cybercrime
        portals (such as 1930 and cybercrime.gov.in), or qualified legal advice.
      </p>
      <h3>3. Credentials Safety</h3>
      <p>
        Never submit banking passwords, OTPs, UPI PINs, ATM PINs, or CVV numbers to DRISHTARA.
      </p>
    </div>
  );
}
