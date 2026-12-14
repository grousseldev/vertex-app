import polyline from "@mapbox/polyline";
import "leaflet/dist/leaflet.css";
import { useMemo } from "react";
import { MapContainer, Polyline, TileLayer } from "react-leaflet";
import type { Trace } from "../api/traces/types";
import { FitBounds } from "./FitBounds";

export interface TraceMapProps {
    traces: Trace[]
    selectedId: number | null
    setSelectedId: (id: number | null) => void
    hoveredId: number | null

}

export interface DecodedPolylineTrace {
    id: number
    decodedPolyline: [number, number][] | undefined
}

export function TraceMap(props: TraceMapProps) {
    const ZOOM = 6

    const decodedTraces = useMemo<DecodedPolylineTrace[]>(() => {
        return props.traces.map((trace) => {
            return { id: trace.id, decodedPolyline: trace.polyline ? polyline.decode(trace.polyline) : undefined }
        })
    },
        [props.traces])

    const selectedTrace = props.selectedId ? decodedTraces.find((it) => it.id === props.selectedId) : undefined
    const hoveredTrace = props.hoveredId ? decodedTraces.find((it) => it.id === props.hoveredId) : undefined

    return <MapContainer center={[46.6, 2.4]} zoom={ZOOM} className="h-[calc(100svh-2rem)] w-full">
        <TileLayer
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        {decodedTraces.map((it) => it.decodedPolyline && (
            <Polyline key={it.id}
                positions={it.decodedPolyline}
                pathOptions={{ color: 'orange' }}
                eventHandlers={{ click: () => props.setSelectedId(it.id) }} />
        ))}
        {hoveredTrace?.decodedPolyline && (
            <Polyline key={`hover-${hoveredTrace.id}`}
                positions={hoveredTrace.decodedPolyline}
                pathOptions={{ color: 'yellow' }}
                eventHandlers={{ click: () => props.setSelectedId(hoveredTrace.id) }} />
        )}
        {selectedTrace?.decodedPolyline && (
            <Polyline key={`select-${selectedTrace.id}`}
                positions={selectedTrace.decodedPolyline}
                pathOptions={{ color: 'green' }}
                eventHandlers={{ click: () => props.setSelectedId(null) }} />
        )}

        <FitBounds decodedTraces={decodedTraces} selectedId={props.selectedId} />
    </MapContainer>
}