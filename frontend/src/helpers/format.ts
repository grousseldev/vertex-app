const distance = new Intl.NumberFormat('fr-FR', {
    style: 'unit',
    unit: 'kilometer',
    maximumFractionDigits: 1,
});

export const formatDistance = (meters: number) => distance.format(meters / 1000);

const ascension = new Intl.NumberFormat('fr-FR', {
    style: 'unit',
    unit: 'meter',
    maximumFractionDigits: 0,
});

export const formatAscension = (meters: number) => ascension.format(meters);

export const formatDuration = (seconds: number) => {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);

    if (hours === 0) return `${minutes} min`
    return `${hours} h ${String(minutes).padStart(2, '0')}`
}

const SPORTS: Record<string, string> = {
    Run: 'Course à pied',
    Ride: 'Vélo',
    Hike: 'Randonnée',
    VirtualRide: 'Home trainer',
    WeightTraining: 'Renforcement',
}

export const formatSport = (type: string) => SPORTS[type] ?? type

const date = new Intl.DateTimeFormat('fr-FR', {
    dateStyle: 'medium',
    timeStyle: 'short',
})

export const formatDate = (iso: string) => date.format(new Date(iso))