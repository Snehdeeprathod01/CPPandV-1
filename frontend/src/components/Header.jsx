import React, { useState, useEffect } from 'react';

export default function Header({ stats, user, onLogout }) {
    const [currentTime, setCurrentTime] = useState(new Date());

    useEffect(() => {
        const timer = setInterval(() => setCurrentTime(new Date()), 1000);
        return () => clearInterval(timer);
    }, []);

    const formatTime = (date) => {
        return date.toLocaleTimeString('en-US', {
            hour: '2-digit',
            minute: '2-digit',
            second: '2-digit',
            hour12: false,
        });
    };

    const formatDate = (date) => {
        return date.toLocaleDateString('en-US', {
            weekday: 'short',
            month: 'short',
            day: 'numeric',
            year: 'numeric',
        });
    };

    return (
        <header className="header">
            <div className="header-left">
                <div className="header-logo">
                    <div className="header-logo-icon">🛡️</div>
                    <div>
                        <h1>CrimeWatch AI</h1>
                        <span>Predictive Intelligence Platform</span>
                    </div>
                </div>
            </div>

            <div className="header-center">
                <div className="header-status">
                    <span className="status-dot"></span>
                    System Operational
                </div>
                <div className="header-time">
                    <span>{formatDate(currentTime)}</span>
                    {' • '}
                    <span style={{ color: '#f1f5f9', fontWeight: 600 }}>
                        {formatTime(currentTime)}
                    </span>
                </div>
            </div>

            <div className="header-right">
                {stats && (
                    <button className="header-btn danger">
                        ⚠️ {stats.high_risk_zones || 0} Active Alerts
                    </button>
                )}
                {user && (
                    <div className="header-user">
                        <span className="header-user-name">👤 {user.name}</span>
                        <button className="header-btn logout" onClick={onLogout}>
                            🚪 Sign Out
                        </button>
                    </div>
                )}
            </div>
        </header>
    );
}
