import { useState } from "react";
import { useLogout } from "../hooks/useLogout";
import { useTraces } from "../hooks/useTraces";
import { useTracesSync } from "../hooks/useTracesSync";
import { ActivityList } from "./ActivityList";
import { TraceMap } from "./TraceMap";

export interface DashboardProps {
    firstname: string
}

export function Dashboard(props: DashboardProps) {
    const [page, setPage] = useState(1);
    const traces = useTraces(page);
    const logout = useLogout();
    const sync = useTracesSync();
    const [selectedId, setSelectedId] = useState<number | null>(null);
    const [hoveredId, setHoveredId] = useState<number | null>(null);

    const changePage = (nextPage: number) => {
        setPage(nextPage)
        setSelectedId(null)
    }

    return <main className="w-full px-4 py-8">
        <header className="mb-6 flex flex-wrap items-center justify-between gap-4">
            <h1 className="text-2xl font-bold"> Hey {props.firstname} !</h1>
            <div className="flex gap-2">
                <button className="rounded-lg bg-orange-600 px-4 py-2 text-sm font-semibold text-white hover:bg-orange-700 disabled:opacity-50" onClick={() => sync.mutate()} disabled={sync.isPending}>{sync.isPending ? 'Synchronisation…' : 'Synchroniser'}</button>
                <button className="rounded-lg border border-stone-300 px-4 py-2 text-sm font-medium hover:bg-stone-100 dark:border-stone-700 dark:hover:bg-stone-800" onClick={() => logout.mutate()}>Se déconnecter</button>
            </div>
        </header>
        {sync.isSuccess && <p className="mb-4 rounded-lg bg-green-100 px-4 py-2 text-sm text-green-800 dark:bg-green-950 dark:text-green-300">{sync.data.imported} traces importées avec succès.</p>}
        {sync.isError && <p className="mb-4 rounded-lg bg-red-100 px-4 py-2 text-sm text-red-800 dark:bg-red-950 dark:text-red-300">Erreur: {sync.error.message}</p>}

        <div className="grid grid-cols-2 gap-4">
            <div>
                <ActivityList
                    page={page}
                    setPage={changePage}
                    selectedId={selectedId}
                    setSelectedId={setSelectedId}
                    hoveredId={hoveredId}
                    setHoveredId={setHoveredId} />
            </div>
            <div className="sticky top-4 self-start">
                <TraceMap traces={traces.data?.items ?? []}
                    selectedId={selectedId}
                    setSelectedId={setSelectedId}
                    hoveredId={hoveredId} />
            </div>
        </div>
    </main>
}
