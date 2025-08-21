import React, { useState, useEffect } from 'react';
import { useAuth } from '../../contexts/AuthContext';
import { addToFavorites, removeFromFavorites, addToWatchLater, removeFromWatchLater } from '../../services/api';

const ListToggle = ({ movieId, type, initialState = false, size = "md" }) => {
  const { currentUser } = useAuth();
  const [isInList, setIsInList] = useState(initialState);
  const [isLoading, setIsLoading] = useState(false);

  // Determine icon and colors based on type and state
  let icon, activeColor, inactiveColor, title;
  
  if (type === 'favorite') {
    icon = isInList ? 
      <path fill="currentColor" d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"/> : 
      <path fill="currentColor" d="M16.5 3c-1.74 0-3.41.81-4.5 2.09C10.91 3.81 9.24 3 7.5 3 4.42 3 2 5.42 2 8.5c0 3.78 3.4 6.86 8.55 11.54L12 21.35l1.45-1.32C18.6 15.36 22 12.28 22 8.5 22 5.42 19.58 3 16.5 3zm-4.4 15.55l-.1.1-.1-.1C7.14 14.24 4 11.39 4 8.5 4 6.5 5.5 5 7.5 5c1.54 0 3.04.99 3.57 2.36h1.87C13.46 5.99 14.96 5 16.5 5c2 0 3.5 1.5 3.5 3.5 0 2.89-3.14 5.74-7.9 10.05z"/>;
    activeColor = 'text-red-500';
    inactiveColor = 'text-gray-400';
    title = isInList ? 'Remove from favorites' : 'Add to favorites';
  } else {
    icon = isInList ? 
      <path fill="currentColor" d="M17 3H7c-1.1 0-1.99.9-1.99 2L5 21l7-3 7 3V5c0-1.1-.9-2-2-2z"/> : 
      <path fill="currentColor" d="M17 3H7c-1.1 0-1.99.9-1.99 2L5 21l7-3 7 3V5c0-1.1-.9-2-2-2zm0 15-5-2.18L7 18V5h10v13z"/>;
    activeColor = 'text-primary-500';
    inactiveColor = 'text-gray-400';
    title = isInList ? 'Remove from watch later' : 'Add to watch later';
  }

  // Determine size class
  const sizeClass = size === 'sm' ? 'w-5 h-5' : size === 'lg' ? 'w-8 h-8' : 'w-6 h-6';

  // Improve error handling
  const toggleList = async () => {
    if (!currentUser) {
      window.location.href = '/login'; // Redirect to login
      return;
    }
    
    setIsLoading(true);
    
    try {
      if (type === 'favorite') {
        if (isInList) {
          await removeFromFavorites(movieId);
        } else {
          await addToFavorites(movieId);
        }
      } else {
        if (isInList) {
          await removeFromWatchLater(movieId);
        } else {
          await addToWatchLater(movieId);
        }
      }
      
      setIsInList(!isInList);
      // Show a toast notification if you have one
    } catch (error) {
      console.error(`Error toggling ${type}:`, error);
      // Show error notification to user
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <button 
      onClick={toggleList}
      disabled={isLoading}
      className={`rounded-full p-2 transition-colors ${isInList ? activeColor : inactiveColor} hover:bg-dark-600`}
      title={title}
    >
      <svg className={sizeClass} viewBox="0 0 24 24">
        {icon}
      </svg>
    </button>
  );
};

export default ListToggle;
