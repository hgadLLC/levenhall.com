// @ts-check
import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';

export default defineConfig({
  site: 'https://levenhall.com',
  output: 'static',
  integrations: [sitemap()],
  // Bridger, AIGIS and Intelligence are internal tools shown on the Angleton page.
  redirects: {
    // the Practice is the second screen of the About page
    '/services': '/about#practice',
    '/products/griffin': '/griffin',
    '/products/bridger': '/angleton#bridger',
    '/products/aigis': '/angleton#aigis',
    '/products/intelligence': '/angleton#intelligence',
  },
});
