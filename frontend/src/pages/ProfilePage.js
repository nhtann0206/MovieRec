import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import MovieGrid from '../components/ui/MovieGrid';
import UserPreferencesForm from '../components/ui/UserPreferencesForm';
import { 
  getUserReviews, 
  getUserViewingHistory, 
  getWatchLaterList, 
  getFavorites,
  getFriendRequests,
  getFriends
} from '../services/api';

const ProfilePage = () => {
  const { currentUser } = useAuth();
  const [activeTab, setActiveTab] = useState('history');
  const [history, setHistory] = useState([]);
  const [reviews, setReviews] = useState([]);
  const [watchLater, setWatchLater] = useState([]);
  const [favorites, setFavorites] = useState([]);
  const [friends, setFriends] = useState([]);
  const [friendRequests, setFriendRequests] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  
  useEffect(() => {
    const fetchTabData = async () => {
      if (!currentUser) return;
      
      try {
        setLoading(true);
        setError(null);
        
        switch (activeTab) {
          case 'history':
            const historyData = await getUserViewingHistory(currentUser.user_id);
            setHistory(historyData);
            break;
          case 'reviews':
            const reviewsData = await getUserReviews(currentUser.user_id);
            setReviews(reviewsData);
            break;
          case 'watchlater':
            const watchLaterData = await getWatchLaterList();
            setWatchLater(watchLaterData);
            break;
          case 'favorites':
            const favoritesData = await getFavorites();
            setFavorites(favoritesData);
            break;
          case 'friends':
            const [friendsData, requestsData] = await Promise.all([
              getFriends(),
              getFriendRequests()
            ]);
            setFriends(friendsData);
            setFriendRequests(requestsData);
            break;
          case 'preferences':
            // No data to load here, the UserPreferencesForm component will handle it
            break;
          default:
            break;
        }
      } catch (err) {
        console.error(`Error fetching ${activeTab} data:`, err);
        setError(`Failed to load ${activeTab}. Please try again.`);
      } finally {
        setLoading(false);
      }
    };
    
    fetchTabData();
  }, [activeTab, currentUser]);
  
  const formatDate = (dateString) => {
    const options = { year: 'numeric', month: 'short', day: 'numeric' };
    return new Date(dateString).toLocaleDateString(undefined, options);
  };
  
  if (!currentUser) {
    return (
      <div className="container mx-auto px-4 py-8 text-center">
        <h2 className="text-2xl font-bold mb-4">You need to log in to view your profile</h2>
        <Link to="/login" className="btn-primary">Sign In</Link>
      </div>
    );
  }
  
  return (
    <div className="container mx-auto px-4 py-8">
      <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
        {/* Sidebar */}
        <div className="md:col-span-1">
          <div className="bg-dark-800 rounded-lg p-6 shadow-lg">
            <div className="flex flex-col items-center mb-6">
              <div className="w-24 h-24 bg-primary-600 rounded-full flex items-center justify-center text-2xl font-bold mb-3">
                {currentUser.username[0].toUpperCase()}
              </div>
              <h2 className="text-xl font-bold">{currentUser.username}</h2>
              <p className="text-gray-400 text-sm">{currentUser.email}</p>
            </div>
            
            <nav>
              <ul className="space-y-1">
                <li>
                  <button 
                    onClick={() => setActiveTab('history')}
                    className={`w-full text-left px-4 py-2 rounded-md ${activeTab === 'history' ? 'bg-primary-600 text-white' : 'hover:bg-dark-700'}`}
                  >
                    Viewing History
                  </button>
                </li>
                <li>
                  <button 
                    onClick={() => setActiveTab('reviews')}
                    className={`w-full text-left px-4 py-2 rounded-md ${activeTab === 'reviews' ? 'bg-primary-600 text-white' : 'hover:bg-dark-700'}`}
                  >
                    My Reviews
                  </button>
                </li>
                <li>
                  <button 
                    onClick={() => setActiveTab('watchlater')}
                    className={`w-full text-left px-4 py-2 rounded-md ${activeTab === 'watchlater' ? 'bg-primary-600 text-white' : 'hover:bg-dark-700'}`}
                  >
                    Watch Later
                  </button>
                </li>
                <li>
                  <button 
                    onClick={() => setActiveTab('favorites')}
                    className={`w-full text-left px-4 py-2 rounded-md ${activeTab === 'favorites' ? 'bg-primary-600 text-white' : 'hover:bg-dark-700'}`}
                  >
                    Favorites
                  </button>
                </li>
                <li>
                  <button 
                    onClick={() => setActiveTab('friends')}
                    className={`w-full text-left px-4 py-2 rounded-md ${activeTab === 'friends' ? 'bg-primary-600 text-white' : 'hover:bg-dark-700'}`}
                  >
                    Friends
                  </button>
                </li>
                <li>
                  <button 
                    onClick={() => setActiveTab('preferences')}
                    className={`w-full text-left px-4 py-2 rounded-md ${activeTab === 'preferences' ? 'bg-primary-600 text-white' : 'hover:bg-dark-700'}`}
                  >
                    Preferences
                  </button>
                </li>
              </ul>
            </nav>
          </div>
        </div>
        
        {/* Main Content */}
        <div className="md:col-span-3">
          {loading ? (
            <div className="flex justify-center py-12">
              <div className="animate-spin rounded-full h-10 w-10 border-t-2 border-b-2 border-primary-500"></div>
            </div>
          ) : error ? (
            <div className="bg-red-500/10 border border-red-500 text-white px-4 py-3 rounded mb-6">
              {error}
            </div>
          ) : (
            <>
              {activeTab === 'history' && (
                <div>
                  <h2 className="text-2xl font-bold mb-6">Viewing History</h2>
                  {history.length > 0 ? (
                    <div className="space-y-6">
                      {history.map((item) => (
                        <div key={item.id} className="flex bg-dark-800 rounded-md overflow-hidden">
                          <Link to={`/movie/${item.movie.movie_id}`} className="w-24">
                            <img 
                              src={item.movie.poster_url || 'https://via.placeholder.com/150x225?text=No+Poster'} 
                              alt={item.movie.title}
                              className="h-full object-cover"
                            />
                          </Link>
                          <div className="p-4">
                            <Link to={`/movie/${item.movie.movie_id}`} className="text-lg font-medium hover:text-primary-400">
                              {item.movie.title}
                            </Link>
                            <p className="text-sm text-gray-400">
                              Watched on {formatDate(item.viewed_at)}
                            </p>
                          </div>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <p className="text-gray-400">You haven't watched any movies yet.</p>
                  )}
                </div>
              )}
              
              {activeTab === 'reviews' && (
                <div>
                  <h2 className="text-2xl font-bold mb-6">My Reviews</h2>
                  {reviews.length > 0 ? (
                    <div className="space-y-6">
                      {reviews.map((review) => (
                        <div key={review.review_id} className="bg-dark-800 rounded-lg p-4">
                          <div className="flex items-center justify-between mb-3">
                            <Link to={`/movie/${review.movie_id}`} className="text-lg font-medium hover:text-primary-400">
                              {review.movie_title || `Movie #${review.movie_id}`}
                            </Link>
                            <div className="bg-primary-600 text-white text-sm font-bold px-2 py-1 rounded">
                              {review.rating.toFixed(1)}/10
                            </div>
                          </div>
                          <p className="text-gray-300">{review.review_text}</p>
                          <p className="text-sm text-gray-400 mt-2">
                            Posted on {formatDate(review.created_at)}
                          </p>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <p className="text-gray-400">You haven't written any reviews yet.</p>
                  )}
                </div>
              )}
              
              {activeTab === 'watchlater' && (
                <div>
                  <h2 className="text-2xl font-bold mb-6">Watch Later</h2>
                  {watchLater.length > 0 ? (
                    <MovieGrid movies={watchLater.map(item => item.movie)} />
                  ) : (
                    <p className="text-gray-400">Your watch later list is empty.</p>
                  )}
                </div>
              )}
              
              {activeTab === 'favorites' && (
                <div>
                  <h2 className="text-2xl font-bold mb-6">Favorites</h2>
                  {favorites.length > 0 ? (
                    <MovieGrid movies={favorites.map(item => item.movie)} />
                  ) : (
                    <p className="text-gray-400">You haven't added any favorites yet.</p>
                  )}
                </div>
              )}
              
              {activeTab === 'friends' && (
                <div>
                  <h2 className="text-2xl font-bold mb-6">Friends</h2>
                  
                  {/* Friend Requests Section */}
                  {friendRequests.length > 0 && (
                    <div className="mb-8">
                      <h3 className="text-xl font-medium mb-4">Friend Requests</h3>
                      <div className="space-y-4">
                        {friendRequests.map((request) => (
                          <div key={request.id} className="bg-dark-800 rounded-lg p-4 flex justify-between items-center">
                            <div>
                              <p className="font-medium">{request.user.username}</p>
                              <p className="text-sm text-gray-400">{request.user.email}</p>
                            </div>
                            <div className="flex space-x-2">
                              <button 
                                onClick={() => {/* Implement accept handler */}}
                                className="bg-green-600 text-white px-3 py-1 rounded-md text-sm hover:bg-green-700"
                              >
                                Accept
                              </button>
                              <button 
                                onClick={() => {/* Implement reject handler */}}
                                className="bg-dark-600 text-white px-3 py-1 rounded-md text-sm hover:bg-dark-500"
                              >
                                Decline
                              </button>
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                  
                  {/* Friends List */}
                  <h3 className="text-xl font-medium mb-4">Your Friends</h3>
                  {friends.length > 0 ? (
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      {friends.map((friend) => (
                        <div key={friend.id} className="bg-dark-800 rounded-lg p-4 flex justify-between items-center">
                          <div>
                            <p className="font-medium">{friend.user.username}</p>
                            <p className="text-sm text-gray-400">{friend.user.email}</p>
                          </div>
                          <button className="text-primary-400 hover:text-primary-300">
                            View Profile
                          </button>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <p className="text-gray-400">You haven't added any friends yet.</p>
                  )}
                  
                  {/* Add Friend Form */}
                  <div className="mt-8 bg-dark-800 rounded-lg p-4">
                    <h3 className="text-xl font-medium mb-4">Add a Friend</h3>
                    <form className="flex space-x-2">
                      <input 
                        type="text"
                        placeholder="Enter email address"
                        className="input flex-grow"
                      />
                      <button 
                        type="submit"
                        className="btn-primary whitespace-nowrap"
                      >
                        Send Request
                      </button>
                    </form>
                  </div>
                </div>
              )}
              
              {activeTab === 'preferences' && (
                <div>
                  <h2 className="text-2xl font-bold mb-6">Your Preferences</h2>
                  <div className="bg-dark-800 rounded-lg p-6">
                    <UserPreferencesForm />
                  </div>
                </div>
              )}
            </>
          )}
        </div>
      </div>
    </div>
  );
};

export default ProfilePage;
