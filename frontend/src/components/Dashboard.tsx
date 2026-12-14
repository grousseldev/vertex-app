import { useLogout } from "../hooks/useLogout"
import { useTracesSync } from "../hooks/useTracesSync";
import { ActivityList } from "./ActivityList";

export interface DashboardProps {
    firstname: string
}

export function Dashboard(props: DashboardProps) {
    const logout = useLogout();
    const sync = useTracesSync();


    return <>
        <h1> Hi {props.firstname} !</h1>
        <button onClick={() => logout.mutate()}>Se déconnecter</button>
        <button onClick={() => sync.mutate()} disabled={sync.isPending}>{sync.isPending ? 'Synchronisation…' : 'Synchroniser'}</button>
        {sync.isSuccess && <p>{sync.data.imported} traces importées avec succès.</p>}
        {sync.isError && <p>Erreur: {sync.error.message}</p>}

        <ActivityList />
    </>
}