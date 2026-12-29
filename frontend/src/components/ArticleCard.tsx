import Link from "next/link";

import { Article } from "@/types/article";

interface ArticleCardProps {
    article: Article;
    listQuery: string;
}

export default function ArticleCard({
    article,
    listQuery,
}: ArticleCardProps) {
    return (
        <article className="article-card">
            {article.category && (
                <span className="article-category">
                    {article.category}
                </span>
            )}

            <h2 className="article-title">
                {article.title}
            </h2>

            <p className="article-summary">
                {article.ai_summary}
            </p>

            <div className="article-actions">
                <Link
                    className="article-link"
                    href={`/articles/${article.id}${listQuery}`}
                >
                    View details →
                </Link>

                <a
                    className="article-link article-external-link"
                    href={article.url}
                    target="_blank"
                    rel="noopener noreferrer"
                >
                    Read original article →
                </a>
            </div>
        </article>
    );
}