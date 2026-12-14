export class ApiError extends Error {
    status: number

    constructor(status: number, message: string) {
        super(message)
        this.status = status
    }
}

export async function request<T>(url: string, init?: RequestInit): Promise<T> {
    const res = await fetch(url, init)

    if (!res.ok) {
        // fetch ne rejette pas sur un 4xx ou un 5xx : à toi de le faire
        const body = await res.json().catch(() => null)
        throw new ApiError(res.status, body?.message ?? res.statusText)
    }

    if (res.status === 204) return undefined as T // pas de corps à lire
    return (await res.json()) as T
}