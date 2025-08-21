import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { getMovieDetails, getSimilarMovies, addToViewingHistory } from '../services/api';
import { useAuth } from '../contexts/AuthContext';
import ReviewForm from '../components/ui/ReviewForm';

const MovieDetailPage = () => {
  const { id } = useParams();
  const [movie, setMovie] = useState(null);
  const [similarMovies, setSimilarMovies] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const { currentUser } = useAuth();
  
  useEffect(() => {
    const fetchMovieData = async () => {
      try {
        setLoading(true);
        
        // Get movie details
        const movieData = await getMovieDetails(id);
        setMovie(movieData);
        
        // Record view if user is logged in
        if (currentUser) {
          try {
            await addToViewingHistory(currentUser.user_id, id);
          } catch (viewErr) {
            console.error('Error recording view:', viewErr);
            // Non-critical, so continue execution
          }
        }
        
        // Get similar movies
        const similar = await getSimilarMovies(id);
        setSimilarMovies(similar || []);
        
      } catch (err) {
        console.error('Error fetching movie details:', err);
        setError('Failed to load movie details');
      } finally {
        setLoading(false);
      }
    };
    
    fetchMovieData();
  }, [id, currentUser]);
  
  if (loading) {
    return (
      <div className="container mx-auto px-4 py-8 flex justify-center items-center min-h-[50vh]">
        <div className="animate-spin rounded-full h-16 w-16 border-t-2 border-b-2 border-primary-500"></div>
      </div>
    );
  }
  
  if (error || !movie) {
    return (
      <div className="container mx-auto px-4 py-8">
        <div className="bg-red-500/10 border border-red-500 text-white px-4 py-3 rounded">
          {error || 'Movie not found'}
        </div>
        <div className="mt-6">
          <Link to="/" className="btn-secondary">Back to Home</Link>
        </div>
      </div>
    );
  }
  
  return (
    <div className="container mx-auto px-4 py-8">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
        {/* Movie Poster */}
        <motion.div 
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="md:col-span-1"
        >
          <img 
            src={movie.poster_url || 'https://via.placeholder.com/500x750?text=No+Poster'} 
            alt={movie.title} 
            className="w-full rounded-lg shadow-lg"
          />
          
          <div className="mt-6">
            <div className="flex items-center space-x-2">
              <div className="bg-primary-600 text-white px-3 py-1 rounded-md">
                {movie.rating.toFixed(1)}/10
              </div>
              
              {movie.release_year && (
                <div className="text-gray-400">
                  {movie.release_year}
                </div>
              )}
            </div>
            
            {movie.genres && movie.genres.length > 0 && (
              <div className="mt-3 flex flex-wrap gap-2">
                {movie.genres.map((genre, index) => (
                  <span key={index} className="bg-dark-700 text-gray-300 px-2 py-1 rounded text-sm">
                    {genre}
                  </span>
                ))}
              </div>
            )}
          </div>
        </motion.div>
        
        {/* Movie Details */}
        <motion.div 
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="md:col-span-2"
        >
          <h1 className="text-3xl md:text-4xl font-bold mb-4">{movie.title}</h1>
          
          <p className="text-gray-300 mb-6 leading-relaxed">
            {movie.description}
          </p>
          
          {movie.director && (
            <div className="mb-4">
              <span className="text-gray-400">Director:</span> {movie.director}
            </div>
          )}
          
          {movie.actors && movie.actors.length > 0 && (
            <div className="mb-6">
              <span className="text-gray-400">Cast:</span> {movie.actors.join(', ')}
            </div>
          )}
          
          {movie.trailer_youtube_id && (
            <div className="mt-6 mb-8">
              <h3 className="text-xl font-medium mb-3">Trailer</h3>
              <div className="aspect-w-16 aspect-h-9">
                <iframe 
                  src={`https://www.youtube.com/embed/${movie.trailer_youtube_id}`} 
                  title={`${movie.title} Trailer`}
                  className="w-full h-64 md:h-96 rounded-lg"
                  frameBorder="0"
                  allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" 
                  allowFullScreen
                ></iframe>
              </div>
            </div>
          )}
          
          <ReviewForm movieId={id} />
        </motion.div>
      </div>
      
      {/* Similar Movies */}
      {similarMovies.length > 0 && (
        <motion.div 
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
          className="mt-12"
        >
          <h2 className="text-2xl font-bold mb-6">Similar Movies</h2>
          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-6">
            {similarMovies.slice(0, 5).map((movie) => (
              <Link to={`/movie/${movie.movie_id}`} key={movie.movie_id} className="card">
                <img 
                  src={movie.poster_url || 'https://via.placeholder.com/300x450?text=No+Poster'} 
                  alt={movie.title}
                  className="w-full aspect-[2/3] object-cover"
                />
                <div className="p-3">
                  <h3 className="font-medium text-lg truncate" title={movie.title}>
                    {movie.title}
                  </h3>
                  <div className="flex justify-between items-center mt-1">
                    <span className="text-primary-500 font-medium">
                      {movie.rating.toFixed(1)}
                    </span>
                    {movie.release_year && (
                      <span className="text-gray-400 text-sm">
                        {movie.release_year}
                      </span>
                    )}
                  </div>
                </div>
              </Link>
            ))}
          </div>
        </motion.div>
      )}
    </div>
  );
};

export default MovieDetailPage;
