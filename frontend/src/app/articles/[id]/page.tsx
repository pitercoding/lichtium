import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";

import { ExternalLinkIcon, GridIcon } from "@/components/Icons";

import { formatDate } from "@/lib/formatDate";
import { toListQuery } from "@/lib/listQuery";
import { SITE_NAME, SOURCE_NAME } from "@/lib/site";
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


// The API only accepts IDs that fit a 32-bit database integer.
function findArticle(id: string) {
    const isValid = /^\d+$/.test(id) && Number(id) <= 2_147_483_647;

    return isValid ? getArticle(Number(id)) : null;
}


function excerpt(text: string, maxLength = 160): string {
    if (text.length <= maxLength) {
        return text;
    }

    return `${text.slice(0, text.lastIndexOf(" ", maxLength))}…`;
}


export async function generateMetadata({
    params,
}: Pick<ArticleDetailsPageProps, "params">): Promise<Metadata> {
    const { id } = await params;
    const article = await findArticle(id);

    if (!article) {
        return { title: "Page not found" };
    }

    const description = excerpt(article.ai_summary);
    // Canonical without the list filters carried by the back link.
    const url = `/articles/${article.id}`;

    return {
        title: article.title,
        description,
        alternates: { canonical: url },
        openGraph: {
            type: "article",
            siteName: SITE_NAME,
            title: article.title,
            description,
            url,
            publishedTime: article.published_at,
            images: "/opengraph-image",
        },
    };
}


export default async function ArticleDetailsPage({
    params,
    searchParams,
}: ArticleDetailsPageProps) {
    const { id } = await params;
    const listQuery = toListQuery(await searchParams);

    const article = await findArticle(id);

    if (!article) {
        notFound();
    }

    const isTranslated = article.title !== article.original_title;

    return (
        <main id="main" className="article-details">
            <Link
                className="article-back-link"
                href={`/${listQuery}`}
            >
                <GridIcon />
                All articles
            </Link>

            <div className="article-meta">
                {article.category && (
                    <span className="article-category">
                        {article.category}
                    </span>
                )}

                <time dateTime={article.published_at}>
                    {formatDate(article.published_at)}
                </time>

                <span>{SOURCE_NAME}</span>
            </div>

            <h1
                className="article-details-title"
                lang={isTranslated ? undefined : "pt-BR"}
            >
                {article.title}
            </h1>

            {isTranslated && (
                <p className="article-original-title">
                    Original title:{" "}
                    <span lang="pt-BR">{article.original_title}</span>
                </p>
            )}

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
                className="article-source-button"
                href={article.url}
                target="_blank"
                rel="noopener noreferrer"
            >
                <ExternalLinkIcon />
                Read the full story on {SOURCE_NAME}
            </a>
        </main>
    );
}