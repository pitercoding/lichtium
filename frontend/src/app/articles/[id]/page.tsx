import Link from "next/link";
import { notFound } from "next/navigation";

import { toListQuery } from "@/lib/listQuery";
import { getArticle } from "@/services/articleService";


interface ArticleDetailsPageProps {
    params: Promise<{
        id: string;
    }>;
    searchParams: Promise<{
        category?: string;
        search?: string;
        page?: string;
    }>;
}


export default async function ArticleDetailsPage({
    params,
    searchParams,
}: ArticleDetailsPageProps) {
    const { id } = await params;
    const listQuery = toListQuery(await searchParams);

    // The API only accepts integer IDs.
    if (!/^\d+$/.test(id)) {
        notFound();
    }

    const article = await getArticle(
        Number(id),
    );

    if (!article) {
        notFound();
    }

    return (
        <main className="article-details">
            <Link
                className="article-back-link"
                href={`/${listQuery}`}
            >
                ← Back to articles
            </Link>

            {article.category && (
                <span className="article-category">
                    {article.category}
                </span>
            )}

            <h1 className="article-details-title">
                {article.title}
            </h1>

            <p className="article-details-date">
                Published on{" "}
                {new Date(
                    article.published_at,
                ).toLocaleDateString("en-US", {
                    year: "numeric",
                    month: "long",
                    day: "numeric",
                })}
            </p>

            <section className="article-details-section article-ai-summary">
                <h2>AI Summary</h2>

                <p>{article.ai_summary}</p>
            </section>

            {article.key_points && (
                <section className="article-details-section">
                    <h2>Key Points</h2>

                    <ul>
                        {article.key_points.map(
                            (point) => (
                                <li key={point}>
                                    {point}
                                </li>
                            ),
                        )}
                    </ul>
                </section>
            )}

            <a
                className="article-link"
                href={article.url}
                target="_blank"
                rel="noopener noreferrer"
            >
                Read original article →
            </a>
        </main>
    );
}