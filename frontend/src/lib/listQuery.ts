export interface ListParams {
    category?: string;
    search?: string;
    page?: number | string;
}


// Builds the query string of the article list, so that filters survive
// redirects and the round trip to an article page.
export function toListQuery({
    category,
    search,
    page,
}: ListParams): string {
    const params = new URLSearchParams();

    if (category) {
        params.set("category", category);
    }

    if (search) {
        params.set("search", search);
    }

    if (Number(page) > 1) {
        params.set("page", String(page));
    }

    const query = params.toString();

    return query ? `?${query}` : "";
}
