import React, { useEffect, useRef, useMemo } from 'react';
import { MapContainer, TileLayer, useMap, Polygon, Popup, CircleMarker, Tooltip } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';

// ── Heatmap Layer using canvas (lightweight alternative to leaflet.heat) ──
function HeatmapLayer({ points }) {
    const map = useMap();

    useEffect(() => {
        if (!points || points.length === 0) return;

        const canvas = document.createElement('canvas');
        const overlay = L.DomUtil.create('div', 'heatmap-overlay');
        overlay.style.position = 'absolute';
        overlay.style.top = '0';
        overlay.style.left = '0';
        overlay.style.pointerEvents = 'none';
        overlay.style.zIndex = '400';

        const pane = map.getPane('overlayPane');

        function drawHeatmap() {
            const size = map.getSize();
            canvas.width = size.x;
            canvas.height = size.y;

            const ctx = canvas.getContext('2d');
            ctx.clearRect(0, 0, canvas.width, canvas.height);

            const radius = Math.max(15, Math.min(40, 30 - map.getZoom() * 1.5));

            points.forEach(point => {
                const pos = map.latLngToContainerPoint([point.lat, point.lng]);
                const intensity = point.intensity || 0.5;

                const gradient = ctx.createRadialGradient(pos.x, pos.y, 0, pos.x, pos.y, radius);
                gradient.addColorStop(0, `rgba(239, 68, 68, ${intensity * 0.6})`);
                gradient.addColorStop(0.4, `rgba(249, 115, 22, ${intensity * 0.4})`);
                gradient.addColorStop(0.7, `rgba(245, 158, 11, ${intensity * 0.2})`);
                gradient.addColorStop(1, 'rgba(245, 158, 11, 0)');

                ctx.beginPath();
                ctx.arc(pos.x, pos.y, radius, 0, Math.PI * 2);
                ctx.fillStyle = gradient;
                ctx.fill();
            });

            overlay.innerHTML = '';
            overlay.appendChild(canvas);

            // Position overlay
            const topLeft = map.containerPointToLayerPoint([0, 0]);
            L.DomUtil.setPosition(overlay, topLeft);
        }

        pane.appendChild(overlay);
        drawHeatmap();

        map.on('moveend zoomend', drawHeatmap);

        return () => {
            map.off('moveend zoomend', drawHeatmap);
            if (overlay.parentNode) {
                overlay.parentNode.removeChild(overlay);
            }
        };
    }, [map, points]);

    return null;
}

// ── Risk Zone Color ──
function getRiskColor(score) {
    if (score >= 0.8) return { fill: '#ef4444', border: '#dc2626', label: 'Critical' };
    if (score >= 0.6) return { fill: '#f97316', border: '#ea580c', label: 'High' };
    if (score >= 0.4) return { fill: '#f59e0b', border: '#d97706', label: 'Medium' };
    if (score >= 0.2) return { fill: '#22c55e', border: '#16a34a', label: 'Low' };
    return { fill: '#3b82f6', border: '#2563eb', label: 'Minimal' };
}

// ── Prediction Zones Layer ──
function PredictionZones({ zones }) {
    if (!zones || zones.length === 0) return null;

    return (
        <>
            {zones.map((zone, idx) => {
                const coords = zone.boundary?.coordinates?.[0];
                if (!coords) return null;

                const leafletCoords = coords.map(c => [c[1], c[0]]); // [lat, lng]
                const riskStyle = getRiskColor(zone.risk_score);

                return (
                    <Polygon
                        key={zone.grid_id || idx}
                        positions={leafletCoords}
                        pathOptions={{
                            color: riskStyle.border,
                            fillColor: riskStyle.fill,
                            fillOpacity: 0.25 + zone.risk_score * 0.3,
                            weight: 1.5,
                            dashArray: zone.risk_score < 0.5 ? '4 4' : undefined,
                        }}
                    >
                        <Popup>
                            <div style={{
                                fontFamily: 'Inter, sans-serif',
                                fontSize: '13px',
                                lineHeight: '1.6',
                                minWidth: '180px',
                            }}>
                                <div style={{
                                    fontWeight: 700,
                                    fontSize: '14px',
                                    marginBottom: '8px',
                                    color: riskStyle.fill,
                                    display: 'flex',
                                    alignItems: 'center',
                                    gap: '6px',
                                }}>
                                    ⚠️ {riskStyle.label} Risk Zone
                                </div>
                                <div><strong>Risk Score:</strong> {(zone.risk_score * 100).toFixed(0)}%</div>
                                <div><strong>Category:</strong> {zone.predicted_category}</div>
                                <div><strong>Predicted Count:</strong> {zone.crime_count_predicted}</div>
                                <div><strong>Confidence:</strong> {(zone.confidence * 100).toFixed(0)}%</div>
                            </div>
                        </Popup>
                    </Polygon>
                );
            })}
        </>
    );
}

// ── Crime Markers Layer ──
function CrimeMarkers({ crimes, onSectorClick, activeSector }) {
    if (!crimes || crimes.length === 0) return null;

    const categoryColors = {
        theft: '#f59e0b',
        assault: '#ef4444',
        burglary: '#a78bfa',
        vandalism: '#22d3ee',
        robbery: '#f97316',
        fraud: '#60a5fa',
        drug_offense: '#34d399',
        homicide: '#f43f5e',
        other: '#94a3b8',
    };

    return (
        <>
            {crimes.slice(0, 200).map((crime, idx) => {
                const coords = crime.location?.coordinates;
                if (!coords) return null;

                return (
                    <CircleMarker
                        key={crime.crime_id || idx}
                        center={[coords[1], coords[0]]}
                        radius={activeSector && crime.sector === activeSector ? 7 : 5}
                        pathOptions={{
                            color: categoryColors[crime.category] || '#94a3b8',
                            fillColor: categoryColors[crime.category] || '#94a3b8',
                            fillOpacity: activeSector
                                ? (crime.sector === activeSector ? 0.9 : 0.2)
                                : 0.7,
                            weight: activeSector && crime.sector === activeSector ? 2 : 1,
                        }}
                        eventHandlers={{
                            click: () => onSectorClick && onSectorClick(crime.sector),
                        }}
                    >
                        <Tooltip direction="top" offset={[0, -5]}>
                            <div style={{ fontSize: '12px', fontFamily: 'Inter, sans-serif' }}>
                                <strong>{(crime.category || 'unknown').replace('_', ' ').toUpperCase()}</strong>
                                <br />
                                {crime.sector} • Severity: {crime.severity}/5
                                <br />
                                {new Date(crime.timestamp).toLocaleDateString()}
                            </div>
                        </Tooltip>
                    </CircleMarker>
                );
            })}
        </>
    );
}

// ── Main Map Component ──
export default function CrimeMap({
    heatmapData,
    riskZones,
    crimes,
    showPredictions,
    showHeatmap,
    stats,
    onSectorClick,
    activeSector,
}) {
    const mapCenter = [18.5204, 73.8567]; // Pune, Maharashtra
    const defaultZoom = 12;

    return (
        <div className="map-area">
            {/* Map Info Overlay */}
            <div className="map-info-overlay">
                <div className="map-info-item">
                    📍 Points: <span className="map-info-value">{heatmapData?.length || 0}</span>
                </div>
                <div className="map-info-item">
                    🔮 Zones: <span className="map-info-value">{riskZones?.length || 0}</span>
                </div>
                <div className="map-info-item">
                    ⚡ Risk: <span className="map-info-value" style={{ color: '#ef4444' }}>
                        {stats?.high_risk_zones || 0} High
                    </span>
                </div>
            </div>

            {/* Map */}
            <div className="map-wrapper">
                <MapContainer
                    center={mapCenter}
                    zoom={defaultZoom}
                    style={{ width: '100%', height: '100%' }}
                    zoomControl={true}
                >
                    {/* Dark map tiles */}
                    <TileLayer
                        attribution='&copy; <a href="https://carto.com/">CARTO</a>'
                        url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
                    />

                    {/* Heatmap Layer */}
                    {showHeatmap && heatmapData && (
                        <HeatmapLayer points={heatmapData} />
                    )}

                    {/* Risk Zone Polygons */}
                    {showPredictions && (
                        <PredictionZones zones={riskZones} />
                    )}

                    {/* Individual Crime Markers */}
                    <CrimeMarkers crimes={crimes} onSectorClick={onSectorClick} activeSector={activeSector} />
                </MapContainer>
            </div>

            {/* Legend */}
            <div className="map-legend">
                <h4>Risk Levels</h4>
                <div className="legend-item">
                    <div className="legend-color" style={{ background: '#ef4444' }}></div>
                    Critical (80-100%)
                </div>
                <div className="legend-item">
                    <div className="legend-color" style={{ background: '#f97316' }}></div>
                    High (60-80%)
                </div>
                <div className="legend-item">
                    <div className="legend-color" style={{ background: '#f59e0b' }}></div>
                    Medium (40-60%)
                </div>
                <div className="legend-item">
                    <div className="legend-color" style={{ background: '#22c55e' }}></div>
                    Low (20-40%)
                </div>
                <div className="legend-item">
                    <div className="legend-color" style={{ background: '#3b82f6' }}></div>
                    Minimal (&lt;20%)
                </div>
            </div>

            {/* Active Sector Banner */}
            {activeSector && (
                <div className="map-sector-banner">
                    📍 Sector: <strong>{activeSector}</strong>
                    <button
                        className="map-sector-clear"
                        onClick={() => onSectorClick && onSectorClick('')}
                    >
                        ✕ Clear
                    </button>
                </div>
            )}
        </div>
    );
}
