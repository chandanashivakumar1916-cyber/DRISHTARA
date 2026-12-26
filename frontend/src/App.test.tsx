import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, beforeEach, expect, test, vi } from 'vitest';
import App from './App';

beforeEach(() => {
  vi.stubGlobal(
    'fetch',
    vi.fn((input: RequestInfo | URL) => {
      const url = String(input);
      if (url.includes('/auth/session')) {
        return Promise.resolve({
          ok: true,
          status: 200,
          headers: new Headers({ 'content-type': 'application/json' }),
          json: async () => ({ authenticated: false, user: null, csrf_token: null }),
        } as Response);
      }
      if (url.includes('/auth/me')) {
        return Promise.resolve({
          ok: false,
          status: 401,
          headers: new Headers({ 'content-type': 'application/json' }),
          json: async () => ({ detail: 'Authentication required. Please sign in to continue.' }),
        } as Response);
      }
      if (url.includes('/guidance/reporting-centre')) {
        return Promise.resolve({
          ok: true,
          status: 200,
          headers: new Headers({ 'content-type': 'application/json' }),
          json: async () => ({
            region: 'India',
            resources: [
              {
                id: 'helpline_1930',
                name: 'National Financial Cyber Fraud Helpline',
                url: 'https://cybercrime.gov.in/',
                phone: '1930',
                category: 'financial_emergency',
                best_for: 'Immediate reporting of financial cyber fraud.',
                notes: 'Call immediately.',
              },
            ],
            disclaimer: 'Complements official services.',
          }),
        } as Response);
      }
      return Promise.resolve({
        ok: true,
        status: 200,
        headers: new Headers({ 'content-type': 'application/json' }),
        json: async () => ({}),
      } as Response);
    }),
  );
});

afterEach(() => {
  vi.unstubAllGlobals();
  localStorage.clear();
});

test('renders DRISHTARA hero, tagline, and provisional badge', async () => {
  render(<App />);
  expect(screen.getAllByText(/DRISHTARA/i).length).toBeGreaterThan(0);
  expect(screen.getAllByText(/Prevent\. Investigate\. Respond\./i).length).toBeGreaterThan(0);
  expect(screen.getByText(/Digital trust starts with clear vision/i)).toBeInTheDocument();
  await waitFor(() => {
    expect(fetch).toHaveBeenCalledWith(
      expect.stringContaining('/auth/session'),
      expect.objectContaining({ credentials: 'include' }),
    );
  });
  expect(fetch).not.toHaveBeenCalledWith(expect.stringContaining('/auth/me'), expect.anything());
});

test('switches interface language to Kannada and Hindi', async () => {
  render(<App />);
  const select = screen.getByLabelText(/Select language/i);

  fireEvent.change(select, { target: { value: 'kn' } });
  await waitFor(() => {
    expect(screen.getByText(/ಡಿಜಿಟಲ್ ವಿಶ್ವಾಸವು ಸ್ಪಷ್ಟ ದೃಷ್ಟಿಯಿಂದ ಆರಂಭವಾಗುತ್ತದೆ/i)).toBeInTheDocument();
  });

  fireEvent.change(select, { target: { value: 'hi' } });
  await waitFor(() => {
    expect(screen.getByText(/डिजिटल विश्वास स्पष्ट दृष्टि से शुरू होता है/i)).toBeInTheDocument();
  });
});

test('toggles dark and light mode attribute on documentElement', async () => {
  render(<App />);
  const toggleBtn = screen.getByRole('button', { name: /Switch to light mode/i });
  fireEvent.click(toggleBtn);
  expect(document.documentElement.getAttribute('data-theme')).toBe('light');
});
