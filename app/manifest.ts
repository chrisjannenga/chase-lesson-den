import type { MetadataRoute } from 'next';

export default function manifest(): MetadataRoute.Manifest {
  return {
    name: "Chase's Lesson Den",
    short_name: 'Lesson Den',
    description: "Chase's daily IXL lessons, check-offs, and weekly plan.",
    start_url: '/',
    display: 'standalone',
    background_color: '#EAF2FC',
    theme_color: '#EAF2FC',
    icons: [{ src: '/icon.svg', sizes: 'any', type: 'image/svg+xml', purpose: 'any' }],
  };
}
