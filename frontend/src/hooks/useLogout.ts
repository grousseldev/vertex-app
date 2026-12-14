import { useMutation, useQueryClient } from "@tanstack/react-query";
import { logout } from "../api/me/api";

export function useLogout() {
    const queryClient = useQueryClient();
    return useMutation({
        mutationFn: logout,
        onSuccess: () => {
            queryClient.setQueryData(['me'], null);
            queryClient.removeQueries({ queryKey: ['traces'] });
        }
    })
}