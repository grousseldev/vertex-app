import { request } from "../http";
import type { SyncResult, TracePage } from "./types";

export function getTraces(page: number, size = 20): Promise<TracePage> {
    const url = new URLSearchParams({ page: String(page), size: String(size) });
    return request<TracePage>(`/api/traces?${url.toString()}`);
}

export function syncTraces(): Promise<SyncResult> {
    return request<SyncResult>('/api/traces/sync', { method: 'POST' });
}