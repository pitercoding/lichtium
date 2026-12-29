import Link from "next/link";

import { PlusCircleIcon } from "@/components/Icons";

import { formatDate } from "@/lib/formatDate";
import { Article } from "@/types/article";

interface ArticleCardProps {
    article: Article;
    listQuery: string;
    featured?: boolean;
    latest?: boolean;
}

export default function ArticleCard({
    article,
    listQuery,
    featured = false,
    latest = false,
}: ArticleCardProps) {
    return (
        <article
            className={
                featured
                    ? "article-card article-card-featured"
                    : "article-card"
            }
        >
            <div className="article-meta">
                {latest && (
                    <span className="article-latest">
                        Latest
                    </span>
                )}

                {article.category && (
                    <span className="article-category">
                        {article.category}
                    </span>
                )}

                <time dateTime={article.published_at}>
                    {formatDate(article.published_at)}
                </time>
            </div>

            <h2
                className="article-title"
                // Untranslated titles are still in Portuguese.
                lang={
                    article.title === article.original_title
                        ? "pt-BR"
                        : undefined
                }
            >
                {/* The only link of the card; CSS stretches it over the card. */}
                <Link href={`/articles/${article.id}${listQuery}`}>
                    {article.title}
                </Link>
            </h2>

            <p className="article-summary">
                {article.ai_summary}
            </p>

            <span className="article-read-more" aria-hidden="true">
                Read more
                <PlusCircleIcon />
            </span>
        </article>
    );
}
