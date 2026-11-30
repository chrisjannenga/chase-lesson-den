export type Mood = 'open' | 'happy' | 'sleepy';

/**
 * The Lesson Den German Shepherd: tall black-tipped ears, a black saddle "cap" over a tan face,
 * a cream muzzle and a black nose. Coat colors come from CSS variables (--fur, --fur-dark, --ear,
 * --muzzle); eyes and nose stay dark in both themes so the face always reads.
 */
export default function Dog({ mood }: { mood: Mood }) {
  return (
    <svg viewBox="0 0 100 90" role="img" aria-label="German Shepherd puppy">
      {/* ears */}
      <path d="M15 46 21 3 45 27z" fill="var(--fur-dark)" />
      <path d="M85 46 79 3 55 27z" fill="var(--fur-dark)" />
      <path d="M22 37 25 15 37 28z" fill="var(--ear)" />
      <path d="M78 37 75 15 63 28z" fill="var(--ear)" />
      {/* head and black saddle cap with a point down the nose bridge */}
      <ellipse cx="50" cy="53" rx="35" ry="30" fill="var(--fur)" />
      <path d="M17 46Q22 23 50 22Q78 23 83 46Q72 37 60 38L50 52L40 38Q28 37 17 46z" fill="var(--fur-dark)" />
      {/* tan "eyebrow" spots */}
      <ellipse cx="35" cy="40.5" rx="3.6" ry="2.4" fill="var(--fur)" />
      <ellipse cx="65" cy="40.5" rx="3.6" ry="2.4" fill="var(--fur)" />
      {/* muzzle */}
      <ellipse cx="50" cy="66" rx="17" ry="13" fill="var(--muzzle)" />
      {mood === 'happy' && (
        <>
          <path d="M29 49q6-8 12 0M59 49q6-8 12 0" fill="none" stroke="#231A14" strokeWidth="3.4" strokeLinecap="round" />
          <path d="M45 69q0 10 5 10t5-10z" fill="#EF6F86" />
        </>
      )}
      {mood === 'sleepy' && (
        <>
          <path d="M29 48h12M59 48h12" stroke="#231A14" strokeWidth="3.4" strokeLinecap="round" />
          <text x="84" y="36" fontSize="14" fontWeight="800" fill="var(--muted)" fontFamily="Nunito,sans-serif">z</text>
          <text x="91" y="25" fontSize="10" fontWeight="800" fill="var(--muted)" fontFamily="Nunito,sans-serif">z</text>
        </>
      )}
      {mood === 'open' && (
        <>
          <ellipse cx="35" cy="48" rx="4.6" ry="5.4" fill="#231A14" />
          <ellipse cx="65" cy="48" rx="4.6" ry="5.4" fill="#231A14" />
          <circle cx="36.6" cy="46" r="1.5" fill="#fff" />
          <circle cx="66.6" cy="46" r="1.5" fill="#fff" />
        </>
      )}
      {/* nose and mouth */}
      <ellipse cx="50" cy="59" rx="7" ry="4.8" fill="#1A1614" />
      <ellipse cx="48" cy="57.6" rx="2" ry="1.1" fill="#fff" opacity=".5" />
      <path d="M50 63.5v3.5M50 67q-3.5 4.5-8 2M50 67q3.5 4.5 8 2" stroke="#1A1614" strokeWidth="2.2" strokeLinecap="round" fill="none" />
    </svg>
  );
}
