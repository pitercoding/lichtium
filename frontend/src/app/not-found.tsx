import Link from "next/link";


// Replaces the default 404, which follows the system color scheme.
export default function NotFound() {
    return (
        <main id="main" className="error-page">
            <h1>Page not found</h1>

            <p>This article or page does not exist.</p>

            <Link
                className="article-link"
                href="/"
            >
                ← Back to articles
            </Link>
        </main>
    );
}
