import React, { useState, useEffect } from 'react';
import { getPersonalizedDashboard } from '../../services/api';
import MovieGrid from '../ui/MovieGrid';
import ContinueWatchingSection from './ContinueWatchingSection';

const PersonalizedDashboard = () => {
  const [dashboardData, setDashboardData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchDashboardData = async () => {
      try {
        setLoading(true);
        const data = await getPersonalizedDashboard();
        setDashboardData(data);
      } catch (err) {
        console.error('Error fetching dashboard data:', err);
        setError('Failed to load your personalized dashboard. Please try again later.');
      } finally {
        setLoading(false);
      }
    };

    fetchDashboardData();
  }, []);

  if (loading) {
    return (
      <div className="flex justify-center items-center py-10">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-primary-500"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-500/10 border border-red-500 text-white p-4 rounded-md">
        <p>{error}</p>
      </div>
    );
  }

  // If no data yet, show a message
  if (!dashboardData) {
    return (
      <div className="text-center py-10">
        <p className="text-gray-400">No personalized recommendations available yet. Start watching movies to get recommendations!</p>
      </div>
    );
  }

  return (
    <div className="space-y-10">
      {/* Continue Watching Section */}
      {dashboardData.continue_watching && dashboardData.continue_watching.length > 0 && (
        <ContinueWatchingSection items={dashboardData.continue_watching} />
      )}

      {/* Time-based Recommendations */}
      {dashboardData.recommendations && dashboardData.recommendations.length > 0 && (
        <MovieGrid 
          movies={dashboardData.recommendations} 
          title={getTimeBasedTitle()} 
        />
      )}

      {/* Trending Now */}
      {dashboardData.trending_now && dashboardData.trending_now.length > 0 && (
        <MovieGrid 
          movies={dashboardData.trending_now} 
          title="Trending Now" 
        />
      )}

      {/* Seasonal Picks */}
      {dashboardData.seasonal_picks && dashboardData.seasonal_picks.length > 0 && (
        <MovieGrid 
          movies={dashboardData.seasonal_picks} 
          title={getSeasonalTitle()} 
        />
      )}
    </div>
  );
};

// Helper function to get time-appropriate section title
function getTimeBasedTitle() {
  const hour = new Date().getHours();
  
  if (hour >= 5 && hour < 12) {
    return "Morning Picks";
  } else if (hour >= 12 && hour < 17) {
    return "Afternoon Recommendations";
  } else if (hour >= 17 && hour < 22) {
    return "Evening Selections";
  } else {
    return "Late Night Watching";
  }
}

// Helper function to get seasonal title based on current month
function getSeasonalTitle() {
  const month = new Date().getMonth(); // 0-11
  
  // Winter (Dec-Feb)
  if (month === 11 || month === 0 || month === 1) {
    return "Winter Favorites";
  } 
  // Spring (Mar-May)
  else if (month >= 2 && month <= 4) {
    return "Spring Selections";
  }
  // Summer (Jun-Aug)
  else if (month >= 5 && month <= 7) {
    return "Summer Blockbusters";
  }
  // Fall (Sep-Nov)
  else {
    return "Fall Classics";
  }
}

export default PersonalizedDashboard;
