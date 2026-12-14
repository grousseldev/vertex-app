import { useEffect, useRef } from "react"
import type { Trace } from "../api/traces/types"
import { formatAscension, formatDate, formatDistance, formatDuration, formatSport } from "../helpers/format"

export interface ActivityCardProps {
    trace: Trace
    isSelected: boolean
    isHovered: boolean
    onSelect: (id: number | null) => void
    onHover: (id: number | null) => void
}

export function ActivityCard(props: ActivityCardProps) {
    const trace = props.trace
    const ref = useRef<HTMLElement>(null)

    useEffect(() => {
        if (props.isSelected) {
            ref.current?.scrollIntoView({ block: 'center', behavior: 'smooth' })
        }
    },
        [props.isSelected])

    function getSelectionStyle() {
        if (props.isSelected) {
            return "border-green-400 bg-green-100 shadow-xl dark:border-green-400 dark:bg-green-950"
        }
        if (props.isHovered) {
            return "border-green-200 bg-white shadow-sm dark:border-green-200 dark:bg-stone-900"
        }
        return "border-stone-200 bg-white shadow-sm dark:border-stone-800 dark:bg-stone-900"
    }

    return <article className={`rounded-xl border ${getSelectionStyle()} p-4`} ref={ref}
        onClick={() => props.onSelect(props.isSelected ? null : trace.id)}
        onMouseEnter={() => props.onHover(trace.id)}
        onMouseLeave={() => props.onHover(null)}>
        <div className="flex items-start justify-between gap-3">
            <h2 className="font-semibold">{trace.name}</h2>
            <p className="shrink-0 rounded-full bg-orange-100 px-2.5 py-0.5 text-xs font-medium text-orange-800 dark:bg-orange-950 dark:text-orange-300">{formatSport(trace.sportType)}</p>
        </div>
        <time className="text-sm text-stone-500 dark:text-stone-400" dateTime={trace.startDate}>{formatDate(trace.startDate)}</time>
        <div className="mt-3 flex gap-6 text-lg font-medium tabular-nums">
            {trace.distanceM > 0 && <span>{formatDistance(trace.distanceM)}</span>}
            <span>{formatDuration(trace.movingTimeS)}</span>
            {trace.elevationGainM > 0 && <span>D+ {formatAscension(trace.elevationGainM)}</span>}
        </div>
    </article >
}
