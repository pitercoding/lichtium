export const SITE_NAME = "Lichtium";

export const SITE_DESCRIPTION =
    "Technology news summarized by AI, with key points and a link to the original story.";

// Name shown for attribution; the only feed collected today.
export const SOURCE_NAME = "Tecnoblog";

// Public address of the site, used in canonical links, Open Graph and sitemap.
export const SITE_URL =
    process.env.SITE_URL ??
    (process.env.VERCEL_PROJECT_PRODUCTION_URL
        ? `https://${process.env.VERCEL_PROJECT_PRODUCTION_URL}`
        : "http://localhost:3000");
