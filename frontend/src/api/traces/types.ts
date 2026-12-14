export interface Trace {
    id: number
    name: string
    sportType: string
    distanceM: number
    movingTimeS: number
    elevationGainM: number
    startDate: string // ISO 8601 : le JSON n'a pas de type date
    polyline: string | null
}

export interface TracePage {
    items: Trace[]
    page: number
    size: number
    total: number
}

export interface SyncResult {
    imported: number
}