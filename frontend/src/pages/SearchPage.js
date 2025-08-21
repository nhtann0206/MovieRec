import React, { useState, useEffect } from 'react';
import { useLocation } from 'react-router-dom';
import { motion } from 'framer-motion';
import MovieGrid from '../components/ui/MovieGrid';
import { searchMovies } from '../services/api';

const SearchPage = () => {
  const location = useLocation();
  const queryParams = new URLSearchParams(location.search);
  const initialQuery = queryParams.get('q') || '';
  
  const [query, setQuery] = useState(initialQuery);
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [useVectorSearch, setUseVectorSearch] = useState(true);
  
  // Search for movies when query changes
  useEffect(() => {
    const performSearch = async () => {
      if (!query.trim()) {
        setResults([]);
        return;
      }
      
      setLoading(true);
      
      try {
        const searchResults = await searchMovies(query, {
          useVectorSearch
        });
        
        setResults(searchResults);
      } catch (error) {
        console.error('Error searching movies:', error);
      } finally {
        setLoading(false);
      }
    };
    
    // Update URL with search query
    const newQueryParams = new URLSearchParams(location.search);
    if (query) {
      newQueryParams.set('q', query);
    } else {
      newQueryParams.delete('q');
    }
    
    const newSearch = newQueryParams.toString();
    const newPath = newSearch ? `${location.pathname}?${newSearch}` : location.pathname;
    
    // Update URL without triggering a navigation/reload
    window.history.replaceState({}, '', newPath);
    
    // Perform search with a small delay
    const timeoutId = setTimeout(performSearch, 300);
    
    return () => clearTimeout(timeoutId);
  }, [query, useVectorSearch, location.pathname, location.search]);
  
  const handleSearchChange = (event) => {
    setQuery(event.target.value);
  };
  
  return (
    <div className="container mx-auto px-4 py-8">
      <motion.div
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        className="max-w-3xl mx-auto mb-8"
      >
        <h1 className="text-3xl font-bold mb-4">Search Movies</h1>
        
        <div className="relative">
          <input
            type="text"
            value={query}
            onChange={handleSearchChange}
            placeholder="Search for movies by title, genre, actors..."
            className="input w-full py-3 pl-10 pr-4 text-lg"
          />
          <div className="absolute inset-y-0 left-0 pl-3 flex items-center text-gray-400">
            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
            </svg>
          </div>
        </div>
        
        <div className="mt-2 flex items-center justify-end">
          <label className="flex items-center cursor-pointer">
            <input
              type="checkbox"
              checked={useVectorSearch}
              onChange={() => setUseVectorSearch(!useVectorSearch)}
              className="form-checkbox h-5 w-5 text-primary-500 rounded-sm border-gray-300 focus:ring-primary-500"
            />
            <span className="ml-2 text-sm text-gray-400">Use semantic search</span>
          </label>
        </div>
      </motion.div>
      
      {loading ? (
        <div className="flex justify-center py-12">
          <div className="animate-spin rounded-full h-16 w-16 border-t-2 border-b-2 border-primary-500"></div>
        </div>
      ) : results.length > 0 ? (
        <MovieGrid movies={results} />
      ) : (
        <div className="text-center py-12">
          <p className="text-gray-400 text-lg">
            {query ? 'No movies found matching your search criteria.' : 'Enter a search term to find movies.'}
          </p>
        </div>
      )}
    </div>
  );
};

export default SearchPage;
