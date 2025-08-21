import React from 'react';
import { Link } from 'react-router-dom';
import ContinueWatchingCard from '../ui/ContinueWatchingCard';

const ContinueWatchingSection = ({ items = [] }) => {
  if (!items || items.length === 0) {
    return null;
  }

  return (
    <div className="mb-10">
      <div className="flex justify-between items-center mb-4">
        <h2 className="text-2xl font-bold">Continue Watching</h2>
        {items.length > 5 && (
          <Link to="/profile/history" className="text-primary-400 hover:text-primary-300 text-sm">
            View all
          </Link>
        )}
      </div>
      
      <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-6">
        {items.map((item, index) => (
          <ContinueWatchingCard key={index} item={item} />
        ))}
      </div>
    </div>
  );
};

export default ContinueWatchingSection;
