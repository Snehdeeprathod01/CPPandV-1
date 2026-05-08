import React, { useState, useEffect, useCallback } from 'react';
import Header from './components/Header';
import Sidebar from './components/Sidebar';
import CrimeMap from './components/CrimeMap';
import AnalyticsPanel from './components/AnalyticsPanel';
import CommandChatbot from './components/CommandChatbot';
import LoginPage from './components/LoginPage';
import { useAuth } from './context/AuthContext';
import {
    getCrimeStats,
    getSectors,
    getCrimes,
    getHeatmapData,
    getRiskZones,
    getFullAnalytics,
    generatePredictions,
    trainModel,
} from './services/api';
import './index.css';

export default function App() {
    const { user, loading: authLoading, logout } = useAuth();

    // ── State ──
    const [stats, setStats] = useState(null);
    const [sectors, setSectors] = useState([]);
    const [crimes, setCrimes] = useState([]);
    const [heatmapData, setHeatmapData] = useState([]);
    const [riskZones, setRiskZones] = useState([]);
    const [analytics, setAnalytics] = useState(null);
    const [loading, setLoading] = useState(false);
    const [trainLoading, setTrainLoading] = useState(false);
    const [predictionStatus, setPredictionStatus] = useState(null); // { type: 'success'|'error', message: '' }
    const [activeTab, setActiveTab] = useState('analytics');
    const [error, setError] = useState(null);

    // Filters
    const [filters, setFilters] = useState({
        category: '',
        sector: '',
        severity: null,
    });

    // Predictions
    const [showPredictions, setShowPredictions] = useState(true);
    const [showHeatmap, setShowHeatmap] = useState(true);
    const [hoursAhead, setHoursAhead] = useState(24);

    // ── Data Fetching ──
    const fetchDashboardData = useCallback(async () => {
        try {
            const analyticsParams = { days: 90 };
            if (filters.sector) analyticsParams.sector = filters.sector;

            const [statsData, sectorsData, analyticsData] = await Promise.all([
                getCrimeStats().catch(() => null),
                getSectors().catch(() => ({ sectors: [] })),
                getFullAnalytics(analyticsParams).catch(() => null),
            ]);

            if (statsData) setStats(statsData);
            if (sectorsData?.sectors) setSectors(sectorsData.sectors);
            if (analyticsData) setAnalytics(analyticsData);
        } catch (err) {
            console.error('Dashboard fetch error:', err);
            setError('Unable to connect to backend. Make sure the API server is running.');
        }
    }, [filters.sector]);

    const fetchMapData = useCallback(async () => {
        try {
            const params = {};
            if (filters.category) params.category = filters.category;
            if (filters.sector) params.sector = filters.sector;
            if (filters.severity) {
                params.severity_min = filters.severity;
                params.severity_max = filters.severity;
            }

            const [heatmap, crimesData, zones] = await Promise.all([
                getHeatmapData(params).catch(() => ({ points: [] })),
                getCrimes({ ...params, limit: 300 }).catch(() => ({ crimes: [] })),
                getRiskZones().catch(() => ({ zones: [] })),
            ]);

            if (heatmap?.points) setHeatmapData(heatmap.points);
            if (crimesData?.crimes) setCrimes(crimesData.crimes);
            if (zones?.zones) setRiskZones(zones.zones);
        } catch (err) {
            console.error('Map data fetch error:', err);
        }
    }, [filters.category, filters.sector, filters.severity]);

    useEffect(() => {
        fetchDashboardData();
        fetchMapData();
    }, [fetchDashboardData, fetchMapData]);

    // Auto-refresh every 60 seconds
    useEffect(() => {
        const interval = setInterval(() => {
            fetchDashboardData();
            fetchMapData();
        }, 60000);
        return () => clearInterval(interval);
    }, [fetchDashboardData, fetchMapData]);

    // ── Handlers ──
    const handleGeneratePredictions = async () => {
        setLoading(true);
        setPredictionStatus(null);
        try {
            const result = await generatePredictions({
                hours_ahead: hoursAhead,
                center_lng: 73.8567,
                center_lat: 18.5204,
                radius_deg: 0.05,
                grid_resolution: 0.01,
            });

            if (result?.predictions) {
                setPredictionStatus({
                    type: 'success',
                    message: `Generated ${result.predictions_count} predictions for ${hoursAhead}h ahead`,
                });
                // Refresh risk zones
                const zones = await getRiskZones().catch(() => ({ zones: [] }));
                if (zones?.zones) setRiskZones(zones.zones);
                fetchDashboardData();
            }
        } catch (err) {
            setPredictionStatus({ type: 'error', message: 'Failed to generate predictions. Is the model trained?' });
        }
        setLoading(false);
    };

    const handleTrainModel = async () => {
        setTrainLoading(true);
        setPredictionStatus(null);
        try {
            const result = await trainModel();
            setPredictionStatus({
                type: 'success',
                message: `Model trained on ${result.records_used} records`,
            });
        } catch (err) {
            setPredictionStatus({ type: 'error', message: 'Training failed. Check backend.' });
        }
        setTrainLoading(false);
    };

    const handleFilterChange = (newFilters) => {
        setFilters(newFilters);
    };

    const handleSectorClick = (sectorName) => {
        setFilters(prev => ({ ...prev, sector: sectorName }));
        if (sectorName) setActiveTab('analytics');
    };

    // ── Auth Gate ──
    if (authLoading) {
        return (
            <div className="auth-loading">
                <div className="login-logo-icon" style={{ fontSize: '3rem' }}>🛡️</div>
                <p style={{ color: 'var(--text-secondary)', marginTop: 16 }}>Loading CrimeWatch AI...</p>
            </div>
        );
    }

    if (!user) {
        return <LoginPage />;
    }

    return (
        <div className="app-container">
            <Header stats={stats} user={user} onLogout={logout} />

            <div className="main-layout">
                {/* Left Sidebar */}
                <Sidebar
                    stats={stats}
                    sectors={sectors}
                    filters={filters}
                    onFilterChange={handleFilterChange}
                    showPredictions={showPredictions}
                    onTogglePredictions={() => setShowPredictions(!showPredictions)}
                    hoursAhead={hoursAhead}
                    onHoursChange={setHoursAhead}
                    onGeneratePredictions={handleGeneratePredictions}
                    onTrainModel={handleTrainModel}
                    loading={loading}
                    trainLoading={trainLoading}
                    predictionStatus={predictionStatus}
                />

                {/* Center: Map */}
                <CrimeMap
                    heatmapData={heatmapData}
                    riskZones={riskZones}
                    crimes={crimes}
                    showPredictions={showPredictions}
                    showHeatmap={showHeatmap}
                    stats={stats}
                    onSectorClick={handleSectorClick}
                    activeSector={filters.sector}
                />

                {/* Right Panel: Analytics + Chatbot */}
                <div className="right-panel">
                    <div className="panel-tabs">
                        <button
                            className={`panel-tab ${activeTab === 'analytics' ? 'active' : ''}`}
                            onClick={() => setActiveTab('analytics')}
                        >
                            📊 Analytics
                        </button>
                        <button
                            className={`panel-tab ${activeTab === 'chatbot' ? 'active' : ''}`}
                            onClick={() => setActiveTab('chatbot')}
                        >
                            🤖 Command AI
                        </button>
                    </div>

                    <div className="panel-content">
                        {activeTab === 'analytics' ? (
                            <AnalyticsPanel analytics={analytics} />
                        ) : (
                            <CommandChatbot />
                        )}
                    </div>
                </div>
            </div>

            {/* Error Banner */}
            {error && (
                <div style={{
                    position: 'fixed',
                    bottom: 20,
                    left: '50%',
                    transform: 'translateX(-50%)',
                    background: 'rgba(239, 68, 68, 0.9)',
                    color: 'white',
                    padding: '10px 24px',
                    borderRadius: 10,
                    fontSize: '0.85rem',
                    fontWeight: 500,
                    zIndex: 9999,
                    backdropFilter: 'blur(8px)',
                    display: 'flex',
                    gap: 12,
                    alignItems: 'center',
                }}>
                    ⚠️ {error}
                    <button
                        onClick={() => { setError(null); fetchDashboardData(); fetchMapData(); }}
                        style={{
                            background: 'rgba(255,255,255,0.2)',
                            border: 'none',
                            color: 'white',
                            padding: '4px 12px',
                            borderRadius: 6,
                            cursor: 'pointer',
                            fontSize: '0.8rem',
                        }}
                    >
                        Retry
                    </button>
                </div>
            )}
        </div>
    );
}
