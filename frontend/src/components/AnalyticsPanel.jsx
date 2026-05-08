import React, { useEffect, useRef } from 'react';
import {
    Chart as ChartJS,
    CategoryScale,
    LinearScale,
    PointElement,
    LineElement,
    BarElement,
    ArcElement,
    Tooltip,
    Legend,
    Filler,
} from 'chart.js';
import { Line, Doughnut, Bar } from 'react-chartjs-2';

ChartJS.register(
    CategoryScale,
    LinearScale,
    PointElement,
    LineElement,
    BarElement,
    ArcElement,
    Tooltip,
    Legend,
    Filler
);

// ── Global Chart.js defaults for dark theme ──
ChartJS.defaults.color = '#94a3b8';
ChartJS.defaults.borderColor = 'rgba(71, 85, 105, 0.2)';
ChartJS.defaults.font.family = "'Inter', sans-serif";
ChartJS.defaults.font.size = 11;

const CATEGORY_COLORS = {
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

const DEFAULT_COLORS = [
    '#3b82f6', '#ef4444', '#f59e0b', '#22d3ee',
    '#a78bfa', '#f97316', '#34d399', '#f43f5e', '#94a3b8',
];

// ── Trend Line Chart ──
function TrendChart({ data }) {
    if (!data || data.length === 0) {
        return <EmptyState text="No trend data available" />;
    }

    const chartData = {
        labels: data.map(d => {
            const parts = d.date.split('-');
            return `${parts[1]}/${parts[2]}`;
        }),
        datasets: [
            {
                label: 'Daily Incidents',
                data: data.map(d => d.count),
                borderColor: '#3b82f6',
                backgroundColor: 'rgba(59, 130, 246, 0.1)',
                borderWidth: 2,
                fill: true,
                tension: 0.4,
                pointRadius: 0,
                pointHoverRadius: 5,
                pointHoverBackgroundColor: '#3b82f6',
                pointHoverBorderColor: '#fff',
                pointHoverBorderWidth: 2,
            },
        ],
    };

    const options = {
        responsive: true,
        maintainAspectRatio: false,
        interaction: {
            intersect: false,
            mode: 'index',
        },
        plugins: {
            legend: { display: false },
            tooltip: {
                backgroundColor: '#1e293b',
                borderColor: 'rgba(71, 85, 105, 0.3)',
                borderWidth: 1,
                titleFont: { weight: '600' },
                bodyFont: { size: 12 },
                padding: 10,
                cornerRadius: 8,
            },
        },
        scales: {
            x: {
                grid: { display: false },
                ticks: { maxTicksLimit: 8, font: { size: 10 } },
            },
            y: {
                beginAtZero: true,
                grid: {
                    color: 'rgba(71, 85, 105, 0.15)',
                    drawBorder: false,
                },
                ticks: { font: { size: 10 } },
            },
        },
    };

    return (
        <div className="chart-container">
            <div className="chart-header">
                <div>
                    <div className="chart-title">📈 Crime Trend</div>
                    <div className="chart-subtitle">Daily incident count (90 days)</div>
                </div>
            </div>
            <div className="chart-canvas-wrapper">
                <Line data={chartData} options={options} />
            </div>
        </div>
    );
}

// ── Category Doughnut Chart ──
function CategoryChart({ data }) {
    if (!data || data.length === 0) {
        return <EmptyState text="No category data available" />;
    }

    const chartData = {
        labels: data.map(d => d.category?.replace('_', ' ').replace(/\b\w/g, c => c.toUpperCase())),
        datasets: [
            {
                data: data.map(d => d.count),
                backgroundColor: data.map(
                    (d, i) => CATEGORY_COLORS[d.category] || DEFAULT_COLORS[i % DEFAULT_COLORS.length]
                ),
                borderColor: '#111827',
                borderWidth: 2,
                hoverOffset: 6,
            },
        ],
    };

    const options = {
        responsive: true,
        maintainAspectRatio: false,
        cutout: '65%',
        plugins: {
            legend: {
                position: 'right',
                labels: {
                    boxWidth: 10,
                    boxHeight: 10,
                    padding: 8,
                    font: { size: 10 },
                    usePointStyle: true,
                    pointStyle: 'rectRounded',
                },
            },
            tooltip: {
                backgroundColor: '#1e293b',
                borderColor: 'rgba(71, 85, 105, 0.3)',
                borderWidth: 1,
                padding: 10,
                cornerRadius: 8,
                callbacks: {
                    label: (ctx) => {
                        const total = ctx.dataset.data.reduce((a, b) => a + b, 0);
                        const pct = ((ctx.parsed / total) * 100).toFixed(1);
                        return ` ${ctx.label}: ${ctx.parsed} (${pct}%)`;
                    },
                },
            },
        },
    };

    return (
        <div className="chart-container">
            <div className="chart-header">
                <div>
                    <div className="chart-title">🎯 Crime Distribution</div>
                    <div className="chart-subtitle">By category (90 days)</div>
                </div>
            </div>
            <div className="chart-canvas-wrapper">
                <Doughnut data={chartData} options={options} />
            </div>
        </div>
    );
}

// ── Hourly Bar Chart ──
function HourlyChart({ data }) {
    if (!data || data.length === 0 || data.every(d => d.count === 0)) {
        return <EmptyState text="No hourly data available" />;
    }

    const maxCount = Math.max(...data.map(d => d.count));

    const chartData = {
        labels: data.map(d => `${String(d.hour).padStart(2, '0')}:00`),
        datasets: [
            {
                label: 'Incidents',
                data: data.map(d => d.count),
                backgroundColor: data.map(d => {
                    const intensity = maxCount > 0 ? d.count / maxCount : 0;
                    if (intensity > 0.8) return 'rgba(239, 68, 68, 0.7)';
                    if (intensity > 0.6) return 'rgba(249, 115, 22, 0.7)';
                    if (intensity > 0.4) return 'rgba(245, 158, 11, 0.7)';
                    return 'rgba(59, 130, 246, 0.5)';
                }),
                borderRadius: 4,
                borderSkipped: false,
                maxBarThickness: 16,
            },
        ],
    };

    const options = {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: { display: false },
            tooltip: {
                backgroundColor: '#1e293b',
                borderColor: 'rgba(71, 85, 105, 0.3)',
                borderWidth: 1,
                padding: 10,
                cornerRadius: 8,
            },
        },
        scales: {
            x: {
                grid: { display: false },
                ticks: {
                    maxTicksLimit: 12,
                    font: { size: 9 },
                    callback: (_, i) => (i % 3 === 0 ? `${String(i).padStart(2, '0')}h` : ''),
                },
            },
            y: {
                beginAtZero: true,
                grid: {
                    color: 'rgba(71, 85, 105, 0.15)',
                    drawBorder: false,
                },
                ticks: { font: { size: 10 } },
            },
        },
    };

    return (
        <div className="chart-container">
            <div className="chart-header">
                <div>
                    <div className="chart-title">🕐 Hourly Pattern</div>
                    <div className="chart-subtitle">Crime by hour of day</div>
                </div>
            </div>
            <div className="chart-canvas-wrapper">
                <Bar data={chartData} options={options} />
            </div>
        </div>
    );
}

// ── Sector Bar Chart ──
function SectorChart({ data }) {
    if (!data || data.length === 0) {
        return <EmptyState text="No sector data available" />;
    }

    const sorted = [...data].sort((a, b) => b.count - a.count).slice(0, 8);

    const chartData = {
        labels: sorted.map(d => d.sector),
        datasets: [
            {
                label: 'Crimes',
                data: sorted.map(d => d.count),
                backgroundColor: sorted.map((_, i) =>
                    DEFAULT_COLORS[i % DEFAULT_COLORS.length] + '99'
                ),
                borderRadius: 4,
                maxBarThickness: 28,
            },
        ],
    };

    const options = {
        responsive: true,
        maintainAspectRatio: false,
        indexAxis: 'y',
        plugins: {
            legend: { display: false },
            tooltip: {
                backgroundColor: '#1e293b',
                borderColor: 'rgba(71, 85, 105, 0.3)',
                borderWidth: 1,
                padding: 10,
                cornerRadius: 8,
            },
        },
        scales: {
            x: {
                beginAtZero: true,
                grid: {
                    color: 'rgba(71, 85, 105, 0.15)',
                    drawBorder: false,
                },
                ticks: { font: { size: 10 } },
            },
            y: {
                grid: { display: false },
                ticks: { font: { size: 10 } },
            },
        },
    };

    return (
        <div className="chart-container">
            <div className="chart-header">
                <div>
                    <div className="chart-title">📍 Sector Breakdown</div>
                    <div className="chart-subtitle">Crime count by sector</div>
                </div>
            </div>
            <div className="chart-canvas-wrapper">
                <Bar data={chartData} options={options} />
            </div>
        </div>
    );
}

// ── Empty State ──
function EmptyState({ text }) {
    return (
        <div className="chart-container" style={{ textAlign: 'center', padding: '32px 16px' }}>
            <div style={{ fontSize: '2rem', marginBottom: 8 }}>📊</div>
            <div style={{ color: 'var(--text-tertiary)', fontSize: '0.8rem' }}>{text}</div>
        </div>
    );
}

// ── Main Analytics Panel ──
export default function AnalyticsPanel({ analytics }) {
    if (!analytics) {
        return (
            <div style={{ padding: 16 }}>
                <div className="loading-shimmer" style={{ height: 200, marginBottom: 14 }}></div>
                <div className="loading-shimmer" style={{ height: 200, marginBottom: 14 }}></div>
                <div className="loading-shimmer" style={{ height: 200 }}></div>
            </div>
        );
    }

    return (
        <div>
            <TrendChart data={analytics.trend_data} />
            <CategoryChart data={analytics.category_distribution} />
            <HourlyChart data={analytics.hourly_distribution} />
            <SectorChart data={analytics.sector_stats} />
        </div>
    );
}
