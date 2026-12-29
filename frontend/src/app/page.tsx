import { redirect } from "next/navigation";

import ArticleCard from "@/components/ArticleCard";
import Pagination from "@/components/Pagination";
import { toListQuery } from "@/lib/listQuery";
import { getArticles } from "@/services/articleService";


interface HomeProps {
  searchParams: Promise<{
    category?: string;
    search?: string;
    page?: string;
  }>;
}


export default async function Home({
  searchParams,
}: HomeProps) {
  const params = await searchParams;

  // One featured article plus a grid that fills 3 and 2 columns.
  const limit = 13;

  // The upper bound keeps the offset within what the API can handle.
  const page = Math.min(
    1_000_000,
    Math.max(1, Math.floor(Number(params.page)) || 1),
  );

  const offset = (page - 1) * limit;

  const data = await getArticles({
    category: params.category,
    search: params.search,
    limit,
    offset,
  });

  const totalPages = Math.ceil(
    data.total / limit,
  );

  const lastPage = Math.max(1, totalPages);

  if (page > lastPage) {
    redirect(`/${toListQuery({ ...params, page: lastPage })}`);
  }

  const listQuery = toListQuery({ ...params, page });

  const [featured, ...others] = data.items;
  const isFirstUnfiltered = page === 1 && !params.category && !params.search;

  let heading = params.category ? `${params.category} news` : "Latest News";

  if (params.search) {
    heading = `Results for “${params.search}”`;
  }

  return (
    <main id="main">
      <h1>{heading}</h1>

      <p>
        {data.total} {data.total === 1 ? "article" : "articles"}
        {params.search && params.category ? ` in ${params.category}` : ""}
      </p>

      {featured ? (
        <>
          <ArticleCard
            article={featured}
            listQuery={listQuery}
            featured
            latest={isFirstUnfiltered}
          />

          <div className="article-grid">
            {others.map((article) => (
              <ArticleCard
                key={article.id}
                article={article}
                listQuery={listQuery}
              />
            ))}
          </div>
        </>
      ) : (
        <div className="empty-state">
          <h2>No articles found</h2>

          <p>
            Try changing your search or category
            filter.
          </p>
        </div>
      )}

      {totalPages > 1 && (
        <Pagination
          currentPage={page}
          totalPages={totalPages}
        />
      )}
    </main>
  );
}