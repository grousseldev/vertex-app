import { ApiError, request } from "../http";
import type { Me } from "./types";

export async function getMe(): Promise<Me | null> {
    try {
        return await request<Me>('/api/me');
    } catch (error) {
        if (error instanceof ApiError && error.status === 401) return null
        throw error
    }
}

export function logout(): Promise<void> {
    return request<void>('/api/auth/logout', { method: 'POST' });
}