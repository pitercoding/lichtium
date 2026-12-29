import type { MetadataRoute } from "next";
import { connection } from "next/server";

import { SITE_URL } from "@/lib/site";
import { getArticles } from "@/services/articleService";
import { Article } from "@/types/article";


// Largest page the API accepts.
const PAGE_SIZE = 100;


async function getAllArticles(): Promise<Article[]> {
    const articles: Article[] = [];
    let total = 0;

    do {
        const data = await getArticles({
            limit: PAGE_SIZE,
            offset: articles.length,
        });

        if (data.items.length === 0) {
            break;
        }

        articles.push(...data.items);
        total = data.total;
    } while (articles.length < total);

    return articles;
}


export default async function sitemap(): Promise<MetadataRoute.Sitemap> {
    // Read at request time: the API is not available during the build.
    await connection();

    const articles = await getAllArticles();

    return [
        {
            url: SITE_URL,
            changeFrequency: "daily",
        },
        ...articles.map((article) => ({
            url: `${SITE_URL}/articles/${article.id}`,
            lastModified: article.published_at,
        })),
    ];
}
