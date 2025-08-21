import React from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';

const ContinueWatchingCard = ({ item }) => {
  const { movie, progress, last_watched } = item;
  
  // Format time since last watched
  const formatTimeAgo = (dateString) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffInSeconds = Math.floor((now - date) / 1000);
    
    if (diffInSeconds < 60) {
      return 'Just now';
    } else if (diffInSeconds < 3600) {
      const minutes = Math.floor(diffInSeconds / 60);
      return `${minutes}m ago`;
    } else if (diffInSeconds < 86400) {
      const hours = Math.floor(diffInSeconds / 3600);
      return `${hours}h ago`;
    } else {
      const days = Math.floor(diffInSeconds / 86400);
      return `${days}d ago`;
    }
  };
  
  // Default image if poster_url is empty
  const posterUrl = movie.poster_url || 'https://via.placeholder.com/300x450?text=No+Poster';
  
  // Calculate progress percentage
  const progressPercentage = Math.round(progress * 100);
  
  return (
    <motion.div
      whileHover={{ scale: 1.05 }}
      transition={{ duration: 0.2 }}
      className="bg-dark-800 rounded-lg overflow-hidden shadow-lg"
    >
      <Link to={`/movie/${movie.movie_id}`}>
        <div className="relative pb-[150%]">
          <img
            src={posterUrl}
            alt={movie.title}
            className="absolute top-0 left-0 w-full h-full object-cover"
          />
          
          <div className="absolute top-2 right-2 bg-primary-600 text-white text-xs font-bold px-2 py-1 rounded">
            {formatTimeAgo(last_watched)}
          </div>
          
          <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black/80 to-transparent p-3">
            <div className="mb-2">
              <div className="flex justify-between text-xs mb-1">
                <span className="text-gray-300">{progressPercentage}% completed</span>
              </div>
              <div className="w-full bg-dark-600 rounded-full h-1.5">
                <div 
                  className="bg-primary-600 h-1.5 rounded-full" 
                  style={{ width: `${progressPercentage}%` }}
                ></div>
              </div>
            </div>
          </div>
        </div>
        
        <div className="p-3">
          <h3 className="font-medium text-white truncate" title={movie.title}>
            {movie.title}
          </h3>
          
          {movie.genres && movie.genres.length > 0 && (
            <div className="mt-1 flex flex-wrap gap-1">
              {movie.genres.slice(0, 1).map((genre, index) => (
                <span key={index} className="text-xs bg-dark-700 text-gray-400 px-2 py-0.5 rounded">
                  {genre}
                </span>
              ))}
              {movie.genres.length > 1 && (
                <span className="text-xs bg-dark-700 text-gray-400 px-2 py-0.5 rounded">
                  +{movie.genres.length - 1}
                </span>
              )}
            </div>
          )}
        </div>
      </Link>
    </motion.div>
  );
};

export default ContinueWatchingCard;
