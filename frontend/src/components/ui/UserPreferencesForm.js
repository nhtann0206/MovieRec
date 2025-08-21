import React, { useState, useEffect } from 'react';
import { getUserPreferences, updateUserPreferences } from '../../services/api';

const commonGenres = [
  'Action', 'Adventure', 'Animation', 'Comedy', 'Crime', 'Documentary',
  'Drama', 'Family', 'Fantasy', 'History', 'Horror', 'Music', 'Mystery',
  'Romance', 'Science Fiction', 'Thriller', 'War', 'Western'
];

const UserPreferencesForm = () => {
  const [preferences, setPreferences] = useState({
    preferred_genres: [],
    preferred_era: { start: 1980, end: 2099 }, 
    preferred_directors: [],
    max_movie_length: 180
  });
  
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [success, setSuccess] = useState(false);
  const [error, setError] = useState('');
  
  // Load user preferences
  useEffect(() => {
    const loadPreferences = async () => {
      try {
        setLoading(true);
        const userPreferences = await getUserPreferences();
        
        if (userPreferences) {
          setPreferences(prev => ({
            ...prev,
            preferred_genres: userPreferences.preferred_genres || [],
            preferred_era: userPreferences.preferred_era || { start: 1980, end: 2099 },
            preferred_directors: userPreferences.preferred_directors || [],
            max_movie_length: userPreferences.max_movie_length || 180
          }));
        }
      } catch (err) {
        console.error('Error loading preferences:', err);
        setError('Failed to load your preferences');
      } finally {
        setLoading(false);
      }
    };
    
    loadPreferences();
  }, []);
  
  const handleGenreToggle = (genre) => {
    setPreferences(prev => {
      if (prev.preferred_genres.includes(genre)) {
        return {
          ...prev,
          preferred_genres: prev.preferred_genres.filter(g => g !== genre)
        };
      } else {
        return {
          ...prev,
          preferred_genres: [...prev.preferred_genres, genre]
        };
      }
    });
  };
  
  const handleEraChange = (field, value) => {
    setPreferences(prev => ({
      ...prev,
      preferred_era: {
        ...prev.preferred_era,
        [field]: parseInt(value)
      }
    }));
  };
  
  const handleDirectorAdd = (e) => {
    if (e.key === 'Enter' && e.target.value.trim()) {
      e.preventDefault();
      const director = e.target.value.trim();
      
      if (!preferences.preferred_directors.includes(director)) {
        setPreferences(prev => ({
          ...prev,
          preferred_directors: [...prev.preferred_directors, director]
        }));
      }
      
      e.target.value = '';
    }
  };
  
  const handleDirectorRemove = (director) => {
    setPreferences(prev => ({
      ...prev,
      preferred_directors: prev.preferred_directors.filter(d => d !== director)
    }));
  };
  
  const handleMaxLengthChange = (e) => {
    setPreferences(prev => ({
      ...prev,
      max_movie_length: parseInt(e.target.value)
    }));
  };
  
  const handleSubmit = async (e) => {
    e.preventDefault();
    
    try {
      setSaving(true);
      setError('');
      setSuccess(false);
      
      await updateUserPreferences(preferences);
      setSuccess(true);
      
      // Clear success message after 3 seconds
      setTimeout(() => setSuccess(false), 3000);
    } catch (err) {
      console.error('Error saving preferences:', err);
      setError('Failed to save preferences');
    } finally {
      setSaving(false);
    }
  };
  
  if (loading) {
    return (
      <div className="flex justify-center py-8">
        <div className="animate-spin rounded-full h-10 w-10 border-t-2 border-b-2 border-primary-500"></div>
      </div>
    );
  }
  
  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      {error && (
        <div className="bg-red-500/10 border border-red-500 text-white px-4 py-3 rounded">
          {error}
        </div>
      )}
      
      {success && (
        <div className="bg-green-500/10 border border-green-500 text-white px-4 py-3 rounded">
          Your preferences have been saved!
        </div>
      )}
      
      {/* Preferred Genres */}
      <div>
        <h3 className="text-lg font-medium mb-3">Preferred Genres</h3>
        <div className="flex flex-wrap gap-2">
          {commonGenres.map(genre => (
            <button
              key={genre}
              type="button"
              onClick={() => handleGenreToggle(genre)}
              className={`px-3 py-1 rounded-full text-sm ${
                preferences.preferred_genres.includes(genre)
                  ? 'bg-primary-600 text-white'
                  : 'bg-dark-700 text-gray-300 hover:bg-dark-600'
              }`}
            >
              {genre}
            </button>
          ))}
        </div>
      </div>
      
      {/* Preferred Era */}
      <div>
        <h3 className="text-lg font-medium mb-3">Preferred Era</h3>
        <div className="flex gap-4">
          <div className="w-1/2">
            <label className="block text-sm text-gray-400 mb-1">From Year</label>
            <input
              type="number"
              min="1900"
              max="2099"
              value={preferences.preferred_era.start}
              onChange={(e) => handleEraChange('start', e.target.value)}
              className="input w-full"
            />
          </div>
          <div className="w-1/2">
            <label className="block text-sm text-gray-400 mb-1">To Year</label>
            <input
              type="number"
              min="1900"
              max="2099"
              value={preferences.preferred_era.end}
              onChange={(e) => handleEraChange('end', e.target.value)}
              className="input w-full"
            />
          </div>
        </div>
      </div>
      
      {/* Preferred Directors */}
      <div>
        <h3 className="text-lg font-medium mb-3">Preferred Directors</h3>
        <div className="mb-2">
          <input
            type="text"
            placeholder="Enter a director name and press Enter"
            className="input w-full"
            onKeyDown={handleDirectorAdd}
          />
        </div>
        <div className="flex flex-wrap gap-2">
          {preferences.preferred_directors.map((director, index) => (
            <div key={index} className="bg-dark-700 px-3 py-1 rounded-full flex items-center">
              <span className="text-sm">{director}</span>
              <button
                type="button"
                onClick={() => handleDirectorRemove(director)}
                className="ml-2 text-gray-400 hover:text-white"
              >
                <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
          ))}
        </div>
      </div>
      
      {/* Maximum Movie Length */}
      <div>
        <h3 className="text-lg font-medium mb-3">Maximum Movie Length</h3>
        <div className="flex items-center gap-3">
          <input
            type="range"
            min="60"
            max="240"
            step="15"
            value={preferences.max_movie_length}
            onChange={handleMaxLengthChange}
            className="w-full"
          />
          <span className="text-sm bg-dark-700 px-2 py-1 rounded">
            {preferences.max_movie_length} minutes
          </span>
        </div>
      </div>
      
      {/* Submit Button */}
      <div className="pt-4">
        <button
          type="submit"
          disabled={saving}
          className="btn-primary w-full flex justify-center items-center"
        >
          {saving ? (
            <>
              <div className="animate-spin rounded-full h-4 w-4 border-t-2 border-b-2 border-white mr-2"></div>
              Saving...
            </>
          ) : (
            'Save Preferences'
          )}
        </button>
      </div>
    </form>
  );
};

export default UserPreferencesForm;
