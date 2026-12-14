import { Dashboard } from './components/Dashboard';
import { useMe } from './hooks/useMe'

function App() {
  const me = useMe();

  if (me.isPending) return <p>Chargement...</p>
  if (me.isError) return <p>Impossible de joindre le serveur.</p>
  if (!me.data) return <a href="/api/auth/strava/login">Se connecter avec Strava</a>

  return <Dashboard firstname={me.data.firstname} />
}

export default App
