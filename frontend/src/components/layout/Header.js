import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../../contexts/AuthContext';
import SearchBar from '../ui/SearchBar';

const Header = () => {
  const { currentUser, logout } = useAuth();
  const navigate = useNavigate();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  
  const handleLogout = () => {
    logout();
    navigate('/');
  };

  const handleClearCache = () => {
    if (window.confirm('This will clear all cached data and refresh the page. Continue?')) {
      window.clearAppCache();
    }
  };
  
  return (
    <header className="bg-dark-800 shadow-md">
      <div className="container mx-auto px-4 py-4">
        <div className="flex flex-col md:flex-row md:items-center md:justify-between">
          <div className="flex justify-between items-center">
            <Link to="/" className="text-xl font-bold text-white">
              Movie<span className="text-primary-500">Recs</span>
            </Link>
            
            <button 
              className="md:hidden text-gray-400 hover:text-white"
              onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            >
              {mobileMenuOpen ? (
                <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              ) : (
                <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
                </svg>
              )}
            </button>
          </div>
          
          <div className={`mt-4 md:mt-0 md:flex items-center space-y-4 md:space-y-0 md:space-x-6 ${mobileMenuOpen ? 'block' : 'hidden md:flex'}`}>
            <nav className="flex flex-col md:flex-row md:items-center space-y-2 md:space-y-0 md:space-x-4">
              <Link to="/" className="text-gray-300 hover:text-white">Home</Link>
              <Link to="/search" className="text-gray-300 hover:text-white">Browse</Link>
            </nav>
            
            <div className="w-full md:w-64">
              <SearchBar />
            </div>
            
            <div className="flex flex-col md:flex-row md:items-center space-y-2 md:space-y-0 md:space-x-3">
              {currentUser ? (
                <>
                  <Link to="/profile" className="text-gray-300 hover:text-white">
                    Profile
                  </Link>
                  <button 
                    onClick={handleClearCache}
                    className="text-gray-300 hover:text-white text-sm"
                    title="Clear cache and refresh data"
                  >
                    Refresh Data
                  </button>
                  <button 
                    onClick={handleLogout}
                    className="text-gray-300 hover:text-white"
                  >
                    Logout
                  </button>
                </>
              ) : (
                <>
                  <Link to="/login" className="text-gray-300 hover:text-white">
                    Sign In
                  </Link>
                  <Link to="/register" className="btn-primary">
                    Sign Up
                  </Link>
                </>
              )}
            </div>
          </div>
        </div>
      </div>
    </header>
  );
};

export default Header;
