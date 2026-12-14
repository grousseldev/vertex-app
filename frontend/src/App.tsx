import { Dashboard } from './components/Dashboard';
import { useMe } from './hooks/useMe'

function App() {
  const me = useMe();

  if (me.isPending) return <p className="p-8 text-center text-stone-500">Chargement...</p>
  if (me.isError) return <p className="p-8 text-center text-red-600">Impossible de joindre le serveur.</p>
  if (!me.data) return (
    <main className="flex min-h-svh items-center justify-center p-4">
      <a href="/api/auth/strava/login" className="rounded-lg bg-orange-600 px-6 py-3 font-semibold text-white hover:bg-orange-700">
        Se connecter avec Strava
      </a>
    </main>
  )

  return <Dashboard firstname={me.data.firstname} />
}

export default App
