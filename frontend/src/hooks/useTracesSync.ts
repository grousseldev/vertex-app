import { useMutation, useQueryClient } from "@tanstack/react-query";
import { syncTraces } from "../api/traces/api";
import { ApiError } from "../api/http";

export function useTracesSync() {
    const queryClient = useQueryClient();
    return useMutation({
        mutationFn: syncTraces,
        onSettled: () => queryClient.invalidateQueries({ queryKey: ['traces'] }),
        onError: (error) => {
            if (error instanceof ApiError && error.status === 401) {
                queryClient.invalidateQueries({ queryKey: ['me'] })
            }
        }
    })
}