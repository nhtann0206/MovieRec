import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Link } from 'react-router-dom';
import MovieGrid from '../components/ui/MovieGrid';
import PersonalizedDashboard from '../components/features/PersonalizedDashboard';
import { getTrendingMovies, getMoviesByGenre } from '../services/api';
import { useAuth } from '../contexts/AuthContext';

const HomePage = () => {
  const [trending, setTrending] = useState([]);
  const [actionMovies, setActionMovies] = useState([]);
  const [comedyMovies, setComedyMovies] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const { currentUser } = useAuth();
  
  useEffect(() => {
    const fetchMovies = async () => {
      try {
        setLoading(true);
        
        // Fetch trending movies - increasing the limit to 20
        const trendingData = await getTrendingMovies({ limit: 20 });
        setTrending(trendingData);
        
        // Fetch action movies - increasing the limit to 15
        const actionData = await getMoviesByGenre('Action', { limit: 15 });
        setActionMovies(actionData);
        
        // Fetch comedy movies - increasing the limit to 15
        const comedyData = await getMoviesByGenre('Comedy', { limit: 15 });
        setComedyMovies(comedyData);
        
      } catch (err) {
        console.error('Error fetching movies:', err);
        setError('Failed to load movies. Please try again later.');
      } finally {
        setLoading(false);
      }
    };
    
    fetchMovies();
  }, []);
  
  if (loading) {
    return (
      <div className="container mx-auto px-4 py-8 flex justify-center items-center min-h-[50vh]">
        <div className="animate-spin rounded-full h-16 w-16 border-t-2 border-b-2 border-primary-500"></div>
      </div>
    );
  }
  
  if (error) {
    return (
      <div className="container mx-auto px-4 py-8">
        <div className="bg-red-500/10 border border-red-500 text-white px-4 py-3 rounded mb-6">
          {error}
        </div>
        <div className="text-center">
          <p className="mb-4">Please check the following:</p>
          <ul className="list-disc text-left max-w-md mx-auto mb-6">
            <li>The backend server is running</li>
            <li>Your database contains movie data</li>
            <li>There are no network connectivity issues</li>
          </ul>
          <Link to="/diagnostic" className="btn-primary">
            Run Diagnostic Check
          </Link>
        </div>
      </div>
    );
  }
  
  return (
    <div className="container mx-auto px-4 py-8">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="mb-12"
      >
        <h1 className="text-4xl font-bold mb-4">Welcome to MovieRecs</h1>
        <p className="text-lg text-gray-300">
          Discover movies you'll love with our AI-powered recommendation system.
        </p>
      </motion.div>
      
      {/* Show personalized dashboard for logged-in users */}
      {currentUser ? (
        <PersonalizedDashboard />
      ) : (
        <>
          {trending.length > 0 && (
            <div className="mb-12">
              <MovieGrid title="Trending Now" movies={trending} />
            </div>
          )}
          
          {actionMovies.length > 0 && (
            <div className="mb-12">
              <MovieGrid title="Action Movies" movies={actionMovies} />
            </div>
          )}
          
          {comedyMovies.length > 0 && (
            <div className="mb-12">
              <MovieGrid title="Comedy Movies" movies={comedyMovies} />
            </div>
          )}
          
          {trending.length === 0 && actionMovies.length === 0 && comedyMovies.length === 0 && (
            <div className="text-center py-10">
              <p className="text-gray-400 mb-4">No movies found. You may need to add movies to your database first.</p>
              <Link to="/diagnostic" className="btn-primary">
                Run Diagnostic Check
              </Link>
            </div>
          )}
        </>
      )}
    </div>
  );
};

export default HomePage;
