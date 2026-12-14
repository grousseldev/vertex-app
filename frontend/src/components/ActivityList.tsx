import { useTraces } from "../hooks/useTraces";
import { ActivityCard } from "./ActivityCard";
import type { Trace } from "../api/traces/types";
import { Pagination } from "./Pagination";

export interface ActivityListProps {
    page: number,
    setPage: (page: number) => void
    selectedId: number | null,
    setSelectedId: (id: number | null) => void
    hoveredId: number | null,
    setHoveredId: (id: number | null) => void
}

export function ActivityList(props: ActivityListProps) {
    const traces = useTraces(props.page);

    if (traces.isPending) return <p className="py-8 text-center text-stone-500">Chargement…</p>
    if (traces.isError) return <p className="py-8 text-center text-red-600">Erreur : {traces.error.message}</p>

    if (traces.data.total === 0) return <p className="py-8 text-center text-stone-500">Aucune activité à afficher.</p>

    return <div className="space-y-4">
        <Pagination page={props.page} pageCount={Math.ceil(traces.data.total / traces.data.size)} onChange={props.setPage} />
        <div className="space-y-3">
            {traces.data.items.map((trace: Trace) => (
                <ActivityCard key={trace.id}
                    trace={trace}
                    isSelected={trace.id === props.selectedId}
                    isHovered={trace.id === props.hoveredId}
                    onSelect={(id) => props.setSelectedId(id)}
                    onHover={(id) => props.setHoveredId(id)} />
            ))}
        </div>
    </div>
}