import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { getTraces } from "../api/traces/api";

export function useTraces(page: number) {
    return useQuery({
        queryKey: ['traces', page],
        queryFn: () => getTraces(page),
        placeholderData: keepPreviousData
    })
}