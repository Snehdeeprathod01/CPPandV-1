/**
 * API service layer for communicating with the FastAPI backend.
 * All endpoints are prefixed with the base URL.
 */

import axios from 'axios';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE,
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' },
});

// ── Auth Interceptor ─ attach JWT token to every request ──────
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('crimewatch_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// ── Auth Endpoints ─────────────────────────────────────────────

export const registerUser = (data) =>
  api.post('/api/auth/register', data).then(r => r.data);

export const loginUser = (data) =>
  api.post('/api/auth/login', data).then(r => r.data);

export const getMe = () =>
  api.get('/api/auth/me').then(r => r.data);

// ── Crime Endpoints ────────────────────────────────────────────

export const getCrimes = (params = {}) =>
  api.get('/api/crimes', { params }).then(r => r.data);

export const getHeatmapData = (params = {}) =>
  api.get('/api/crimes/heatmap', { params }).then(r => r.data);

export const getSectors = () =>
  api.get('/api/crimes/sectors').then(r => r.data);

export const getCrimeStats = () =>
  api.get('/api/crimes/stats').then(r => r.data);

export const createCrime = (data) =>
  api.post('/api/crimes/', data).then(r => r.data);

// ── Prediction Endpoints ───────────────────────────────────────

export const trainModel = () =>
  api.post('/api/predictions/train').then(r => r.data);

export const generatePredictions = (params = {}) =>
  api.get('/api/predictions/generate', { params }).then(r => r.data);

export const getActivePredictions = (params = {}) =>
  api.get('/api/predictions/active', { params }).then(r => r.data);

export const getRiskZones = () =>
  api.get('/api/predictions/zones').then(r => r.data);

// ── Analytics Endpoints ────────────────────────────────────────

export const getTrends = (params = {}) =>
  api.get('/api/analytics/trends', { params }).then(r => r.data);

export const getCategoryDistribution = (params = {}) =>
  api.get('/api/analytics/categories', { params }).then(r => r.data);

export const getHourlyDistribution = (params = {}) =>
  api.get('/api/analytics/hourly', { params }).then(r => r.data);

export const getFullAnalytics = (params = {}) =>
  api.get('/api/analytics/full', { params }).then(r => r.data);

// ── Chat Endpoint ──────────────────────────────────────────────

export const sendChatMessage = (message, conversationHistory = []) =>
  api.post('/api/chat/', { message, conversation_history: conversationHistory })
    .then(r => r.data);

// ── Health ─────────────────────────────────────────────────────

export const healthCheck = () =>
  api.get('/health').then(r => r.data);

export default api;
