import React, { useState, useCallback } from 'react';

const CRIME_CATEGORIES = [
    { value: '', label: 'All Categories' },
    { value: 'theft', label: '🏪 Theft' },
    { value: 'assault', label: '👊 Assault' },
    { value: 'burglary', label: '🏠 Burglary' },
    { value: 'vandalism', label: '🎨 Vandalism' },
    { value: 'robbery', label: '💰 Robbery' },
    { value: 'fraud', label: '📄 Fraud' },
    { value: 'drug_offense', label: '💊 Drug Offense' },
    { value: 'homicide', label: '🔴 Homicide' },
    { value: 'other', label: '📌 Other' },
];

export default function Sidebar({
    stats,
    sectors,
    filters,
    onFilterChange,
    showPredictions,
    onTogglePredictions,
    hoursAhead,
    onHoursChange,
    onGeneratePredictions,
    onTrainModel,
    loading,
    trainLoading,
    predictionStatus,
}) {
    const handleCategoryChange = (e) => {
        onFilterChange({ ...filters, category: e.target.value });
    };

    const handleSectorChange = (e) => {
        onFilterChange({ ...filters, sector: e.target.value });
    };

    const trendIcon = stats?.trend_direction === 'up' ? '📈' : stats?.trend_direction === 'down' ? '📉' : '➡️';
    const trendText = stats?.trend_percentage
        ? `${stats.trend_percentage > 0 ? '+' : ''}${stats.trend_percentage}%`
        : '0%';

    return (
        <aside className="sidebar">
            {/* Stats Overview */}
            <div className="sidebar-section">
                <div className="sidebar-title">📊 Overview</div>
                <div className="stats-grid">
                    <div className="stat-card">
                        <div className="stat-value blue">{stats?.total_crimes?.toLocaleString() || '—'}</div>
                        <div className="stat-label">Total Records</div>
                    </div>
                    <div className="stat-card">
                        <div className="stat-value orange">{stats?.crimes_last_24h || '—'}</div>
                        <div className="stat-label">Last 24h</div>
                    </div>
                    <div className="stat-card danger">
                        <div className="stat-value red">{stats?.high_risk_zones || '—'}</div>
                        <div className="stat-label">High Risk Zones</div>
                    </div>
                    <div className="stat-card success">
                        <div className="stat-value green">{stats?.active_predictions || '—'}</div>
                        <div className="stat-label">Predictions</div>
                    </div>
                </div>

                {stats && (
                    <div style={{ marginTop: 10, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                        <span style={{ fontSize: '0.75rem', color: 'var(--text-tertiary)' }}>
                            7-Day Trend
                        </span>
                        <span className={`stat-trend ${stats.trend_direction}`}>
                            {trendIcon} {trendText}
                        </span>
                    </div>
                )}
            </div>

            {/* Filters */}
            <div className="sidebar-section">
                <div className="sidebar-title">🔍 Filters</div>

                <div className="filter-group">
                    <label className="filter-label">Crime Type</label>
                    <select
                        className="filter-select"
                        value={filters.category}
                        onChange={handleCategoryChange}
                    >
                        {CRIME_CATEGORIES.map(cat => (
                            <option key={cat.value} value={cat.value}>{cat.label}</option>
                        ))}
                    </select>
                </div>

                <div className="filter-group">
                    <label className="filter-label">Sector</label>
                    <select
                        className="filter-select"
                        value={filters.sector}
                        onChange={handleSectorChange}
                    >
                        <option value="">All Sectors</option>
                        {(sectors || []).map(s => (
                            <option key={s.name} value={s.name}>
                                {s.name} ({s.count} crimes)
                            </option>
                        ))}
                    </select>
                </div>

                <div className="filter-group">
                    <label className="filter-label">Severity</label>
                    <div className="filter-chips">
                        {[1, 2, 3, 4, 5].map(sev => (
                            <span
                                key={sev}
                                className={`chip ${filters.severity === sev ? 'active' : ''}`}
                                onClick={() =>
                                    onFilterChange({
                                        ...filters,
                                        severity: filters.severity === sev ? null : sev,
                                    })
                                }
                            >
                                {'⬤'.repeat(sev)} {sev}
                            </span>
                        ))}
                    </div>
                </div>
            </div>

            {/* Prediction Controls */}
            <div className="sidebar-section">
                <div className="sidebar-title">🔮 Predictions</div>
                <div className="prediction-controls">
                    <div className="toggle-row">
                        <span className="toggle-label">Show Risk Zones</span>
                        <label className="toggle">
                            <input
                                type="checkbox"
                                checked={showPredictions}
                                onChange={onTogglePredictions}
                            />
                            <span className="toggle-slider"></span>
                        </label>
                    </div>

                    <div>
                        <label className="filter-label">Time Horizon</label>
                        <div className="time-horizon-btns">
                            {[24, 48, 72].map(h => (
                                <button
                                    key={h}
                                    className={`horizon-btn ${hoursAhead === h ? 'active' : ''}`}
                                    onClick={() => onHoursChange(h)}
                                >
                                    {h}h
                                </button>
                            ))}
                        </div>
                    </div>

                    <button
                        className="action-btn"
                        onClick={onGeneratePredictions}
                        disabled={loading || trainLoading}
                    >
                        {loading ? '⏳ Generating...' : '🚀 Generate Predictions'}
                    </button>

                    <button
                        className="action-btn train"
                        onClick={onTrainModel}
                        disabled={loading || trainLoading}
                        style={{ marginTop: 4 }}
                    >
                        {trainLoading ? '⏳ Training...' : '🧠 Train ML Model'}
                    </button>

                    {predictionStatus && (
                        <div
                            className={`prediction-status ${predictionStatus.type}`}
                            style={{
                                marginTop: 8,
                                padding: '8px 12px',
                                borderRadius: 8,
                                fontSize: '0.75rem',
                                fontWeight: 500,
                                background: predictionStatus.type === 'success'
                                    ? 'rgba(46, 204, 113, 0.15)'
                                    : 'rgba(231, 76, 60, 0.15)',
                                color: predictionStatus.type === 'success'
                                    ? '#2ecc71'
                                    : '#e74c3c',
                                border: `1px solid ${predictionStatus.type === 'success' ? 'rgba(46, 204, 113, 0.3)' : 'rgba(231, 76, 60, 0.3)'}`,
                            }}
                        >
                            {predictionStatus.type === 'success' ? '✅' : '❌'} {predictionStatus.message}
                        </div>
                    )}
                </div>
            </div>
        </aside>
    );
}
