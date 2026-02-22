import React, { createContext, useContext, useState, useEffect } from 'react';
import { registerUser, loginUser, getMe } from '../services/api';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
    const [user, setUser] = useState(null);
    const [token, setToken] = useState(localStorage.getItem('crimewatch_token'));
    const [loading, setLoading] = useState(true);

    // Validate token on mount
    useEffect(() => {
        const validateToken = async () => {
            if (!token) {
                setLoading(false);
                return;
            }
            try {
                const userData = await getMe();
                setUser(userData);
            } catch {
                // Token invalid or expired
                localStorage.removeItem('crimewatch_token');
                setToken(null);
                setUser(null);
            }
            setLoading(false);
        };
        validateToken();
    }, [token]);

    const login = async (email, password) => {
        const result = await loginUser({ email, password });
        localStorage.setItem('crimewatch_token', result.token);
        setToken(result.token);
        setUser(result.user);
        return result;
    };

    const register = async (name, email, password) => {
        const result = await registerUser({ name, email, password });
        localStorage.setItem('crimewatch_token', result.token);
        setToken(result.token);
        setUser(result.user);
        return result;
    };

    const logout = () => {
        localStorage.removeItem('crimewatch_token');
        setToken(null);
        setUser(null);
    };

    return (
        <AuthContext.Provider value={{ user, token, loading, login, register, logout }}>
            {children}
        </AuthContext.Provider>
    );
}

export function useAuth() {
    const context = useContext(AuthContext);
    if (!context) {
        throw new Error('useAuth must be used within AuthProvider');
    }
    return context;
}
