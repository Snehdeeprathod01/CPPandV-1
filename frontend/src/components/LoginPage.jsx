import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';

export default function LoginPage() {
    const { login, register } = useAuth();
    const [isSignUp, setIsSignUp] = useState(false);
    const [name, setName] = useState('');
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [error, setError] = useState('');
    const [loading, setLoading] = useState(false);

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        setLoading(true);

        try {
            if (isSignUp) {
                if (!name.trim()) {
                    setError('Name is required');
                    setLoading(false);
                    return;
                }
                await register(name, email, password);
            } else {
                await login(email, password);
            }
        } catch (err) {
            const msg = err.response?.data?.detail || err.message || 'Something went wrong';
            setError(msg);
        }
        setLoading(false);
    };

    const toggleMode = () => {
        setIsSignUp(!isSignUp);
        setError('');
    };

    return (
        <div className="login-page">
            {/* Background effects */}
            <div className="login-bg-grid" />
            <div className="login-bg-glow glow-1" />
            <div className="login-bg-glow glow-2" />
            <div className="login-bg-glow glow-3" />

            <div className="login-card">
                {/* Logo / branding */}
                <div className="login-logo">
                    <div className="login-logo-icon">🛡️</div>
                    <h1 className="login-title">CrimeWatch AI</h1>
                    <p className="login-subtitle">
                        {isSignUp
                            ? 'Create your analyst account'
                            : 'Sign in to your dashboard'}
                    </p>
                </div>

                {/* Form */}
                <form className="login-form" onSubmit={handleSubmit}>
                    {isSignUp && (
                        <div className="login-field">
                            <label className="login-label">Full Name</label>
                            <input
                                className="login-input"
                                type="text"
                                placeholder="Enter your name"
                                value={name}
                                onChange={(e) => setName(e.target.value)}
                                autoComplete="name"
                            />
                        </div>
                    )}

                    <div className="login-field">
                        <label className="login-label">Email Address</label>
                        <input
                            className="login-input"
                            type="email"
                            placeholder="you@example.com"
                            value={email}
                            onChange={(e) => setEmail(e.target.value)}
                            required
                            autoComplete="email"
                        />
                    </div>

                    <div className="login-field">
                        <label className="login-label">Password</label>
                        <input
                            className="login-input"
                            type="password"
                            placeholder="••••••••"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            required
                            minLength={6}
                            autoComplete={isSignUp ? 'new-password' : 'current-password'}
                        />
                    </div>

                    {error && (
                        <div className="login-error">
                            ❌ {error}
                        </div>
                    )}

                    <button
                        className="login-btn"
                        type="submit"
                        disabled={loading}
                    >
                        {loading ? (
                            <span className="login-btn-loading">
                                <span className="login-spinner" />
                                {isSignUp ? 'Creating Account...' : 'Signing In...'}
                            </span>
                        ) : (
                            isSignUp ? '🚀 Create Account' : '🔓 Sign In'
                        )}
                    </button>
                </form>

                {/* Toggle mode */}
                <div className="login-toggle">
                    <span className="login-toggle-text">
                        {isSignUp ? 'Already have an account?' : "Don't have an account?"}
                    </span>
                    <button className="login-toggle-btn" onClick={toggleMode} type="button">
                        {isSignUp ? 'Sign In' : 'Sign Up'}
                    </button>
                </div>

                {/* Footer */}
                <div className="login-footer">
                    <div className="login-footer-badge">
                        🔒 Secured with JWT Authentication
                    </div>
                </div>
            </div>
        </div>
    );
}
