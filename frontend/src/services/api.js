import axios from 'axios';

// Create axios instance with API URL from environment variable
const api = axios.create({
  baseURL: process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests if it exists
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  
  // Add cache busting parameter to GET requests
  if (config.method.toLowerCase() === 'get') {
    const cacheBuster = `_cb=${new Date().getTime()}`;
    config.url += (config.url.includes('?') ? '&' : '?') + cacheBuster;
  }
  
  console.log(`API Request: ${config.method.toUpperCase()} ${config.url}`, config.data || config.params);
  return config;
});

// Handle errors globally
api.interceptors.response.use(
  (response) => {
    console.log(`API Response: ${response.status} from ${response.config.url}`, response.data);
    return response.data;
  },
  (error) => {
    const message = error.response?.data?.detail || 'An error occurred';
    console.error('API Error:', {
      url: error.config?.url,
      status: error.response?.status,
      statusText: error.response?.statusText,
      message,
      data: error.response?.data
    });
    return Promise.reject(error.response?.data || error);
  }
);

// Auth endpoints
export const login = async (email, password) => {
  const formData = new FormData();
  formData.append('username', email); // OAuth2 uses 'username' field
  formData.append('password', password);
  
  return api.post('/token', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
};

export const register = async (email, username, password) => {
  return api.post('/register', {
    email,
    username,
    password,
  });
};

// Movie endpoints
export const getMovies = async (params = {}) => {
  return api.get('/movies/', { params });
};

export const getMovieDetails = async (id) => {
  return api.get(`/movies/${id}`);
};

export const searchMovies = async (query, params = {}) => {
  return api.post('/movies/search', {
    query_text: query,  // Make sure we're using query_text here
    skip: params.skip || 0,
    limit: params.limit || 20,
    use_vector_search: params.useVector !== false  // Default to true
  });
};

// Recommendations endpoints
export const getTrendingMovies = async (params = {}) => {
  return api.get('/recommendations/trending', { params });
};

export const getSimilarMovies = async (movieId, params = {}) => {
  return api.get(`/recommendations/similar/${movieId}`, { params });
};

export const getMoviesByGenre = async (genre, params = {}) => {
  return api.get(`/recommendations/genre/${genre}`, { params });
};

export const getUserRecommendations = async (userId, params = {}) => {
  return api.get(`/recommendations/user/${userId}`, { params });
};

// Dashboard endpoints
export const getPersonalizedDashboard = async () => {
  return api.get('/dashboard/personalized');
};

// User endpoints
export const getUserProfile = async (userId) => {
  return api.get(`/users/${userId}`);
};

export const getUserViewingHistory = async (userId, params = {}) => {
  return api.get(`/users/${userId}/history`, { params });
};

export const addToViewingHistory = async (userId, movieId) => {
  return api.post(`/users/${userId}/history`, { movie_id: movieId });
};

export const submitReview = async (userId, movieId, reviewText, rating) => {
  return api.post(`/users/${userId}/reviews`, {
    movie_id: movieId,
    review_text: reviewText,
    rating,
  });
};

export const getUserReviews = async (userId, params = {}) => {
  return api.get(`/users/${userId}/reviews`, { params });
};

// Watch Later endpoints
export const getWatchLaterList = async (params = {}) => {
  return api.get('/lists/watchlater', { params });
};

export const addToWatchLater = async (movieId) => {
  return api.post('/lists/watchlater', { movie_id: movieId });
};

export const removeFromWatchLater = async (movieId) => {
  return api.delete(`/lists/watchlater/${movieId}`);
};

// Favorites endpoints
export const getFavorites = async (params = {}) => {
  return api.get('/lists/favorites', { params });
};

export const addToFavorites = async (movieId) => {
  return api.post('/lists/favorites', { movie_id: movieId });
};

export const removeFromFavorites = async (movieId) => {
  return api.delete(`/lists/favorites/${movieId}`);
};

// User preferences endpoints
export const getUserPreferences = async () => {
  return api.get('/lists/preferences');
};

export const updateUserPreferences = async (preferences) => {
  return api.put('/lists/preferences', preferences);
};

// Friends endpoints
export const getFriends = async () => {
  return api.get('/lists/friends');
};

export const getFriendRequests = async () => {
  return api.get('/lists/friends/requests');
};

export const sendFriendRequest = async (friendId) => {
  return api.post('/lists/friends/request', { friend_id: friendId });
};

export const respondToFriendRequest = async (requestId, action) => {
  return api.put(`/lists/friends/requests/${requestId}/${action}`);
};

// Shared recommendations endpoints
export const getReceivedRecommendations = async (includeViewed = false) => {
  return api.get('/lists/recommendations/received', { 
    params: { include_viewed: includeViewed } 
  });
};

export const shareRecommendation = async (movieId, recipientId, message = '') => {
  return api.post('/lists/recommendations/share', {
    movie_id: movieId,
    recipient_id: recipientId,
    message
  });
};

export const markRecommendationViewed = async (recommendationId) => {
  return api.put(`/lists/recommendations/${recommendationId}/mark-viewed`);
};

export default api;
