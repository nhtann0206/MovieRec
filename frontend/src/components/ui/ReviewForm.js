import React, { useState } from 'react';
import { useAuth } from '../../contexts/AuthContext';
import { submitReview } from '../../services/api';
import { motion } from 'framer-motion';

const ReviewForm = ({ movieId, onReviewSubmitted }) => {
  const { currentUser } = useAuth();
  const [reviewText, setReviewText] = useState('');
  const [rating, setRating] = useState(7);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState(false);
  
  // Handle form submission
  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!currentUser) {
      setError('Please login to submit a review');
      return;
    }
    
    if (!reviewText.trim()) {
      setError('Review text cannot be empty');
      return;
    }
    
    try {
      setError('');
      setLoading(true);
      
      await submitReview(
        currentUser.user_id,
        movieId,
        reviewText,
        rating
      );
      
      // Clear form and show success message
      setReviewText('');
      setRating(7);
      setSuccess(true);
      
      // Hide success message after 3 seconds
      setTimeout(() => setSuccess(false), 3000);
      
      // Notify parent component
      if (onReviewSubmitted) {
        onReviewSubmitted();
      }
      
    } catch (err) {
      setError(err.detail || 'Failed to submit review');
    } finally {
      setLoading(false);
    }
  };
  
  // Rating options
  const ratingOptions = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10];
  
  return (
    <motion.div 
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      className="bg-dark-700 rounded-lg p-6"
    >
      <h3 className="text-xl font-medium mb-4">Write a Review</h3>
      
      {!currentUser && (
        <div className="bg-blue-500/10 border border-blue-500 text-blue-400 px-4 py-2 rounded mb-4">
          Please <a href="/login" className="underline">sign in</a> to leave a review.
        </div>
      )}
      
      {error && (
        <div className="bg-red-500/10 border border-red-500 text-red-500 px-4 py-2 rounded mb-4">
          {error}
        </div>
      )}
      
      {success && (
        <div className="bg-green-500/10 border border-green-500 text-green-500 px-4 py-2 rounded mb-4">
          Your review has been submitted successfully!
        </div>
      )}
      
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label htmlFor="rating" className="block text-sm font-medium mb-1">
            Rating
          </label>
          <div className="flex items-center space-x-1">
            {ratingOptions.map(value => (
              <button
                key={value}
                type="button"
                onClick={() => setRating(value)}
                className={`w-8 h-8 rounded-full flex items-center justify-center transition-colors ${
                  rating === value 
                    ? 'bg-primary-500 text-white' 
                    : 'bg-dark-600 text-gray-400 hover:bg-dark-500'
                }`}
              >
                {value}
              </button>
            ))}
          </div>
        </div>
        
        <div>
          <label htmlFor="reviewText" className="block text-sm font-medium mb-1">
            Your Review
          </label>
          <textarea
            id="reviewText"
            value={reviewText}
            onChange={(e) => setReviewText(e.target.value)}
            disabled={!currentUser || loading}
            rows={4}
            className="input w-full resize-none"
            placeholder="Share your thoughts about this movie..."
          />
        </div>
        
        <button
          type="submit"
          disabled={!currentUser || loading}
          className="btn-primary"
        >
          {loading ? 'Submitting...' : 'Submit Review'}
        </button>
      </form>
    </motion.div>
  );
};

export default ReviewForm;
