import {
    Article,
    ArticlePaginationResponse,
} from "@/types/article";


// Used only on the server, so it is not exposed to the browser.
const API_URL = process.env.API_URL;

// The API sleeps when idle and news changes only when the pipeline runs:
// cached responses keep most visits from waiting for it to wake up.
const CACHE = { next: { revalidate: 3600 } };


interface GetArticlesParams {
    category?: string;
    search?: string;
    limit?: number;
    offset?: number;
}


export async function getArticles(
    params?: GetArticlesParams,
): Promise<ArticlePaginationResponse> {
    const searchParams = new URLSearchParams();

    if (params?.category) {
        searchParams.set(
            "category",
            params.category,
        );
    }

    if (params?.search) {
        searchParams.set(
            "search",
            params.search,
        );
    }

    if (params?.limit !== undefined) {
        searchParams.set(
            "limit",
            params.limit.toString(),
        );
    }

    if (params?.offset !== undefined) {
        searchParams.set(
            "offset",
            params.offset.toString(),
        );
    }

    const queryString = searchParams.toString();

    const url = queryString
        ? `${API_URL}/articles?${queryString}`
        : `${API_URL}/articles`;

    const response = await fetch(url, CACHE);

    if (!response.ok) {
        throw new Error("Failed to fetch articles.");
    }

    return response.json();
}

export async function getCategories(): Promise<string[]> {
    const response = await fetch(`${API_URL}/categories`, CACHE);

    if (!response.ok) {
        throw new Error("Failed to fetch categories.");
    }

    return response.json();
}

export async function getArticle(
    id: number,
): Promise<Article | null> {
    const response = await fetch(`${API_URL}/articles/${id}`, CACHE);

    // Only a 404 means "no such article"; other failures are real errors.
    if (response.status === 404) {
        return null;
    }

    if (!response.ok) {
        throw new Error("Failed to fetch article.");
    }

    return response.json();
}