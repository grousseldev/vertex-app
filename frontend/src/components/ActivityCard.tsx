import type { Trace } from "../api/traces/types"
import { formatAscension, formatDate, formatDistance, formatDuration, formatSport } from "../helpers/format"

export interface ActivityCardProps {
    trace: Trace
}

export function ActivityCard({ trace }: ActivityCardProps) {
    return <article>
        <h2>{trace.name}</h2>
        <p>{formatSport(trace.sportType)}</p>
        <time dateTime={trace.startDate}>{formatDate(trace.startDate)}</time>
        <div>
            {trace.distanceM > 0 && <span>{formatDistance(trace.distanceM)}</span>}
            <span> {formatDuration(trace.movingTimeS)} </span>
            {trace.elevationGainM > 0 && <span>D+ {formatAscension(trace.elevationGainM)}</span>}
        </div>
    </article>
}