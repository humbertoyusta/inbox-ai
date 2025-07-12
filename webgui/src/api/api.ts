export interface Message {
    id: number;
    source: string;
    content: string;
    category: string;
    entities: string[];
    created_at: string;
    updated_at: string;
}

export interface MessagesResponse {
    messages: Message[];
}

export interface CategoriesResponse {
    categories: string[];
}

export interface SourcesResponse {
    sources: string[];
}

export type SortColumn = 'created_at' | 'updated_at' | 'id' | 'source' | 'category';
export type SortOrder = 'asc' | 'desc';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export async function fetchMessages(
    source?: string,
    category?: string,
    entities?: string[],
    sortBy: SortColumn = 'created_at',
    sortOrder: SortOrder = 'desc',
    createdAfter?: string
): Promise<MessagesResponse> {
    const params = new URLSearchParams();

    if (source) {
        params.append('source', source);
    }

    if (category) {
        params.append('category', category);
    }

    if (entities && entities.length > 0) {
        entities.forEach(entity => params.append('entities', entity));
    }

    if (createdAfter) {
        params.append('created_after', createdAfter);
    }

    params.append('sort_by', sortBy);
    params.append('sort_order', sortOrder);

    const response = await fetch(`${API_BASE_URL}/v1/messages?${params}`);

    if (!response.ok) {
        throw new Error(`Failed to fetch messages: ${response.statusText}`);
    }

    return response.json();
}

export async function fetchCategories(): Promise<CategoriesResponse> {
    const response = await fetch(`${API_BASE_URL}/v1/categories`);

    if (!response.ok) {
        throw new Error(`Failed to fetch categories: ${response.statusText}`);
    }

    return response.json();
}

export async function fetchSources(): Promise<SourcesResponse> {
    const response = await fetch(`${API_BASE_URL}/v1/sources`);

    if (!response.ok) {
        throw new Error(`Failed to fetch sources: ${response.statusText}`);
    }

    return response.json();
}
