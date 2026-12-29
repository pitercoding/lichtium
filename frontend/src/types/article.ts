export interface Article {
    id: number;
    title: string;
    original_title: string;
    url: string;
    published_at: string;
    ai_summary: string;
    key_points: string[] | null;
    category: string | null;
}

export interface ArticlePaginationResponse {
    items: Article[];
    total: number;
    limit: number;
    offset: number;
}