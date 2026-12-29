"use client";


interface ErrorPageProps {
    error: Error & {
        digest?: string;
    };
    retry: () => void;
}


export default function ErrorPage({
    retry,
}: ErrorPageProps) {
    return (
        <main id="main" className="error-page">
            <h1>Something went wrong</h1>

            <p>We couldn&apos;t load the articles. Please try again.</p>

            <button
                type="button"
                onClick={() => retry()}
            >
                Try again
            </button>
        </main>
    );
}