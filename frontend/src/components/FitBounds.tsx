import { useEffect } from "react";
import { useMap } from "react-leaflet";
import type { DecodedPolylineTrace } from "./TraceMap";

export interface FitBoundsProps {
    decodedTraces: DecodedPolylineTrace[]
    selectedId: number | null
}

export function FitBounds(props: FitBoundsProps) {
    const map = useMap()

    useEffect(() => {
        const selected = props.selectedId ? props.decodedTraces.find((trace) => trace.id === props.selectedId) : undefined
        if (selected?.decodedPolyline) {
            map.fitBounds(selected.decodedPolyline)
            return
        }
        const allTraces = props.decodedTraces.flatMap((trace) => trace.decodedPolyline ?? [])
        if (allTraces.length === 0) {
            return
        }
        map.fitBounds(allTraces, { padding: [20, 20] })
    },
        [map, props.decodedTraces, props.selectedId])

    return null
}