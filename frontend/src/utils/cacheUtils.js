/**
 * Utilities to manage frontend cache
 */

/**
 * Clear all application cache including localStorage and sessionStorage
 */
export const clearAllCache = () => {
  // Clear localStorage (except auth data)
  const keysToKeep = ['user', 'token']; 
  Object.keys(localStorage).forEach(key => {
    if (!keysToKeep.includes(key)) {
      localStorage.removeItem(key);
    }
  });
  
  // Clear sessionStorage completely
  sessionStorage.clear();
  
  console.log('Application cache cleared');
  return true;
};

/**
 * Setup global cache clearing function in development environment
 */
export const setupCacheClearing = () => {
  // Make available in both development and production
  window.clearAppCache = () => {
    clearAllCache();
    // Reload the page to refresh all components
    window.location.reload();
  };
  
  console.info('Cache clearing utility available. Run window.clearAppCache() to clear cache and refresh');
};
