/**
 * Provisional geometric placeholder logo mark: minimal shield + intelligent lens.
 * Palette: Deep Burgundy (#3B0A1E), Ivory (#FFFFF0), Coffee Brown (#6F4E37).
 * NOTE: Replace with final custom vector artwork after brand/trademark clearance.
 */
export function DrishtaraLogo({ size = 34 }: { size?: number }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 40 40"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      role="img"
      aria-label="DRISHTARA shield and intelligent lens logo mark"
    >
      <path
        d="M20 3L6 8.5V19.5C6 28.1 11.9 35.1 20 37.5C28.1 35.1 34 28.1 34 19.5V8.5L20 3Z"
        fill="#3B0A1E"
        stroke="#FFFFF0"
        strokeWidth="2.1"
      />
      <circle cx="20" cy="19.5" r="7" stroke="#6F4E37" strokeWidth="2.2" />
      <circle cx="20" cy="19.5" r="2.7" fill="#FFFFF0" />
      <path d="M25.2 24.7L28.5 28" stroke="#FFFFF0" strokeWidth="2.1" strokeLinecap="round" />
    </svg>
  );
}
