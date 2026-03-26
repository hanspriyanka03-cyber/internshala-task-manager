import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => { logout(); navigate('/login'); };

  return (
    <nav className="navbar">
      <div className="navbar-brand">
        <Link to="/dashboard">Task Manager</Link>
      </div>
      <div className="navbar-links">
        <Link to="/dashboard">Dashboard</Link>
        {user?.role === 'admin' && <Link to="/admin">Admin Panel</Link>}
        <span className="user-info">{user?.username} ({user?.role})</span>
        <button className="btn btn-sm btn-outline" onClick={handleLogout}>Logout</button>
      </div>
    </nav>
  );
}
