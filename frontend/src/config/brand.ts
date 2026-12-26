/**
 * Configurable product identity.
 * Working name "DRISHTARA" is PROVISIONAL until trademark/domain clearance.
 */
export const BRAND = {
  name: import.meta.env.VITE_APP_NAME || 'DRISHTARA',
  tagline: 'Prevent. Investigate. Respond.',
  statusLabel: 'Provisional Brand',
  region: 'India',
  currency: 'INR',
  timezone: 'Asia/Kolkata',
  apiBaseUrl: import.meta.env.VITE_API_BASE_URL || '/api/v1',
  officialLinks: {
    cybercrimePortal: 'https://cybercrime.gov.in/',
    sancharSaathi: 'https://www.sancharsaathi.gov.in/',
    helpline: '1930',
  },
} as const;
