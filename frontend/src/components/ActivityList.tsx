import { useState } from "react";
import { useTraces } from "../hooks/useTraces";
import { ActivityCard } from "./ActivityCard";
import type { Trace } from "../api/traces/types";
import { Pagination } from "./Pagination";

export function ActivityList() {
    const [page, setPage] = useState(1);
    const traces = useTraces(page);

    if (traces.isPending) return <p>Chargement…</p>
    if (traces.isError) return <p>Erreur : {traces.error.message}</p>

    if (traces.data.total === 0) return <p>Aucune activité à afficher.</p>

    return <>
        <Pagination page={page} pageCount={Math.ceil(traces.data.total / traces.data.size)} onChange={setPage} />
        {traces.data.items.map((trace: Trace) => <ActivityCard trace={trace} key={trace.id} />)}
    </>
}