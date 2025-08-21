import React from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';

const MovieCard = ({ movie }) => {
  // Default image if poster_url is empty
  const posterUrl = movie.poster_url || 'https://via.placeholder.com/300x450?text=No+Poster';
  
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
          
          <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black/80 to-transparent p-3">
            <div className="flex items-center justify-between">
              <span className="bg-primary-600 text-white text-xs font-bold px-2 py-1 rounded">
                {movie.rating.toFixed(1)}
              </span>
              
              {movie.release_year && (
                <span className="text-xs text-gray-300">
                  {movie.release_year}
                </span>
              )}
            </div>
          </div>
        </div>
        
        <div className="p-3">
          <h3 className="font-medium text-white truncate" title={movie.title}>
            {movie.title}
          </h3>
          
          {movie.genres && movie.genres.length > 0 && (
            <div className="mt-1 flex flex-wrap gap-1">
              {movie.genres.slice(0, 2).map((genre, index) => (
                <span key={index} className="text-xs bg-dark-700 text-gray-400 px-2 py-0.5 rounded">
                  {genre}
                </span>
              ))}
              {movie.genres.length > 2 && (
                <span className="text-xs bg-dark-700 text-gray-400 px-2 py-0.5 rounded">
                  +{movie.genres.length - 2}
                </span>
              )}
            </div>
          )}
        </div>
      </Link>
    </motion.div>
  );
};

export default MovieCard;
