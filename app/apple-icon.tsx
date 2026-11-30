import { ImageResponse } from 'next/og';

export const size = { width: 180, height: 180 };
export const contentType = 'image/png';

/** Home screen icon for iOS, which ignores icon.svg. Full-bleed and opaque: iOS rounds the corners itself. */
export default function AppleIcon() {
  return new ImageResponse(
    (
      <div style={{ width: '100%', height: '100%', display: 'flex', background: '#CFE2FA' }}>
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="180" height="180">
          <g transform="translate(0 4)">
            <path d="M15 46 21 3 45 27z" fill="#2B2421" />
            <path d="M85 46 79 3 55 27z" fill="#2B2421" />
            <path d="M22 37 25 15 37 28z" fill="#E2B48A" />
            <path d="M78 37 75 15 63 28z" fill="#E2B48A" />
            <ellipse cx="50" cy="53" rx="35" ry="30" fill="#D39A5B" />
            <path d="M17 46Q22 23 50 22Q78 23 83 46Q72 37 60 38L50 52L40 38Q28 37 17 46z" fill="#2B2421" />
            <ellipse cx="35" cy="40.5" rx="3.6" ry="2.4" fill="#D39A5B" />
            <ellipse cx="65" cy="40.5" rx="3.6" ry="2.4" fill="#D39A5B" />
            <ellipse cx="50" cy="66" rx="17" ry="13" fill="#F3DDBB" />
            <ellipse cx="35" cy="48" rx="4.6" ry="5.4" fill="#231A14" />
            <ellipse cx="65" cy="48" rx="4.6" ry="5.4" fill="#231A14" />
            <circle cx="36.6" cy="46" r="1.5" fill="#fff" />
            <circle cx="66.6" cy="46" r="1.5" fill="#fff" />
            <ellipse cx="50" cy="59" rx="7" ry="4.8" fill="#1A1614" />
            <ellipse cx="48" cy="57.6" rx="2" ry="1.1" fill="#fff" opacity=".5" />
            <path d="M50 63.5v3.5M50 67q-3.5 4.5-8 2M50 67q3.5 4.5 8 2" stroke="#1A1614" strokeWidth="2.2" strokeLinecap="round" fill="none" />
          </g>
        </svg>
      </div>
    ),
    { ...size },
  );
}
