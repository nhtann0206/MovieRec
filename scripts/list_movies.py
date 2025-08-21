#!/usr/bin/env python3
"""
Script to list, search, and export all movies in the database
"""
import os
import sys
import logging
import argparse
import csv
import json
import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
from tabulate import tabulate

# Add project root to path
project_root = Path(__file__).resolve().parent.parent
sys.path.append(str(project_root))

from backend.database.connection import SessionLocal
from backend.database.models import Movie, Genre, Actor
from sqlalchemy import desc, func, or_

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

def get_all_movies(db, filters=None, order_by="title", desc_order=False):
    """
    Get all movies from the database with optional filtering
    
    Args:
        db: Database session
        filters: Dictionary of filter conditions
        order_by: Field to order by
        desc_order: If True, order in descending order
        
    Returns:
        List of movie objects
    """
    query = db.query(Movie)
    
    # Apply filters
    if filters:
        if filters.get("title"):
            query = query.filter(Movie.title.ilike(f"%{filters['title']}%"))
            
        if filters.get("genre"):
            query = query.join(Movie.genres).filter(Genre.name.ilike(f"%{filters['genre']}%"))
            
        if filters.get("year_from"):
            query = query.filter(Movie.release_year >= filters["year_from"])
            
        if filters.get("year_to"):
            query = query.filter(Movie.release_year <= filters["year_to"])
            
        if filters.get("rating_from"):
            query = query.filter(Movie.rating >= filters["rating_from"])
            
        if filters.get("rating_to"):
            query = query.filter(Movie.rating <= filters["rating_to"])
            
        if filters.get("adult_filter") and filters["adult_filter"] == True:
            inappropriate_keywords = ["xxx", "porn", "adult", "erotic", "sex"]
            for keyword in inappropriate_keywords:
                query = query.filter(~Movie.title.ilike(f"%{keyword}%"))
    
    # Apply ordering
    if order_by:
        order_column = getattr(Movie, order_by, Movie.title)
        if desc_order:
            query = query.order_by(desc(order_column))
        else:
            query = query.order_by(order_column)
    
    return query.all()

def format_movie_info(movie):
    """Format movie information for display"""
    return {
        "ID": movie.movie_id,
        "Title": movie.title,
        "Year": movie.release_year or "N/A",
        "Rating": f"{movie.rating:.1f}" if movie.rating else "N/A",
        "Genres": ", ".join(g.name for g in movie.genres) if movie.genres else "N/A",
        "Director": movie.director or "N/A",
        "Has Trailer": "Yes" if movie.trailer_youtube_id else "No",
        "Has Poster": "Yes" if movie.poster_url else "No",
        "Actors Count": len(movie.actors) if movie.actors else 0
    }

def print_movies_table(movies, columns=None):
    """Print movies in a tabular format"""
    if not movies:
        print("No movies found matching your criteria.")
        return
    
    # Default columns if not specified
    if not columns:
        columns = ["ID", "Title", "Year", "Rating", "Genres"]
    
    # Format movie data
    table_data = []
    for movie in movies:
        movie_info = format_movie_info(movie)
        row = [movie_info.get(col, "N/A") for col in columns]
        table_data.append(row)
    
    # Print table
    print(tabulate(table_data, headers=columns, tablefmt="grid"))
    print(f"\nTotal movies: {len(movies)}")

def export_movies(movies, export_format, output_file):
    """
    Export movies to file in specified format
    
    Args:
        movies: List of movie objects
        export_format: Format to export (csv or json)
        output_file: Path to output file
    """
    if not movies:
        logger.warning("No movies to export")
        return False
    
    try:
        # Ensure directory exists
        os.makedirs(os.path.dirname(os.path.abspath(output_file)), exist_ok=True)
        
        if export_format == "csv":
            # Export to CSV
            with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
                # Get all possible fields
                movie_info = format_movie_info(movies[0])
                fieldnames = list(movie_info.keys())
                
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                
                for movie in movies:
                    writer.writerow(format_movie_info(movie))
                    
        elif export_format == "json":
            # Export to JSON
            movie_list = [format_movie_info(movie) for movie in movies]
            with open(output_file, 'w', encoding='utf-8') as jsonfile:
                json.dump(movie_list, jsonfile, indent=2, ensure_ascii=False)
                
        else:
            logger.error(f"Unsupported export format: {export_format}")
            return False
            
        logger.info(f"Exported {len(movies)} movies to {output_file}")
        return True
        
    except Exception as e:
        logger.error(f"Error exporting movies: {e}")
        return False

def generate_stats(db):
    """Generate statistics about the movie database"""
    try:
        movie_count = db.query(func.count(Movie.movie_id)).scalar()
        genre_count = db.query(func.count(Genre.genre_id)).scalar()
        
        # Movies per decade
        decades = db.query(
            (func.floor(Movie.release_year / 10) * 10).label('decade'),
            func.count(Movie.movie_id).label('count')
        ).filter(Movie.release_year.isnot(None)).group_by('decade').order_by('decade').all()
        
        # Top genres
        top_genres = db.query(
            Genre.name,
            func.count(Movie.movie_id).label('count')
        ).join(Genre.movies).group_by(Genre.name).order_by(desc('count')).limit(10).all()
        
        # Rating distribution
        rating_dist = db.query(
            func.round(Movie.rating).label('rating'),
            func.count(Movie.movie_id).label('count')
        ).filter(Movie.rating.isnot(None)).group_by('rating').order_by('rating').all()
        
        # Print stats
        print("\n=== MOVIE DATABASE STATISTICS ===\n")
        print(f"Total Movies: {movie_count}")
        print(f"Total Genres: {genre_count}")
        
        print("\nMovies by Decade:")
        decade_table = [(f"{decade['decade']}s", decade['count']) for decade in decades]
        print(tabulate(decade_table, headers=["Decade", "Count"], tablefmt="simple"))
        
        print("\nTop Genres:")
        genre_table = [(genre.name, genre.count) for genre in top_genres]
        print(tabulate(genre_table, headers=["Genre", "Movie Count"], tablefmt="simple"))
        
        print("\nRating Distribution:")
        rating_table = [(f"{int(row.rating)}/10", row.count) for row in rating_dist]
        print(tabulate(rating_table, headers=["Rating", "Movie Count"], tablefmt="simple"))
        
        return {
            "movie_count": movie_count,
            "genre_count": genre_count,
            "decades": [(d['decade'], d['count']) for d in decades],
            "top_genres": [(g.name, g.count) for g in top_genres],
            "rating_dist": [(r.rating, r.count) for r in rating_dist]
        }
    except Exception as e:
        logger.error(f"Error generating statistics: {e}")
        return None

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description="List and manage movies in the database")
    
    # Filter options
    parser.add_argument("--title", help="Filter by title (substring match)")
    parser.add_argument("--genre", help="Filter by genre (substring match)")
    parser.add_argument("--year-from", type=int, help="Filter by release year (from)")
    parser.add_argument("--year-to", type=int, help="Filter by release year (to)")
    parser.add_argument("--rating-from", type=float, help="Filter by rating (from)")
    parser.add_argument("--rating-to", type=float, help="Filter by rating (to)")
    
    # Display options
    parser.add_argument("--order-by", choices=["title", "release_year", "rating"], default="title",
                        help="Order results by field")
    parser.add_argument("--desc", action="store_true", help="Order in descending order")
    parser.add_argument("--columns", help="Columns to display (comma-separated)")
    parser.add_argument("--limit", type=int, default=100, help="Limit number of results")
    
    # Export options
    parser.add_argument("--export", choices=["csv", "json"], help="Export format")
    parser.add_argument("--output", help="Output file path for export")
    
    # Special options
    parser.add_argument("--stats", action="store_true", help="Show database statistics")
    parser.add_argument("--filter-adult", action="store_true", help="Filter out adult content")
    parser.add_argument("--id", type=int, help="Show details for a specific movie ID")
    
    args = parser.parse_args()
    
    db = SessionLocal()
    
    try:
        # Show stats if requested
        if args.stats:
            generate_stats(db)
            return 0
        
        # Show specific movie details if ID provided
        if args.id:
            movie = db.query(Movie).filter(Movie.movie_id == args.id).first()
            if movie:
                print(f"\nMovie Details for ID {args.id}:")
                print(f"Title: {movie.title}")
                print(f"Release Year: {movie.release_year or 'N/A'}")
                print(f"Rating: {movie.rating or 'N/A'}")
                print(f"Genres: {', '.join(g.name for g in movie.genres) if movie.genres else 'N/A'}")
                print(f"Director: {movie.director or 'N/A'}")
                print(f"Actors: {', '.join(a.name for a in movie.actors[:5]) if movie.actors else 'N/A'}")
                if len(movie.actors) > 5:
                    print(f"  ...and {len(movie.actors) - 5} more")
                print(f"Trailer: {'Yes' if movie.trailer_youtube_id else 'No'}")
                print(f"Poster: {'Yes' if movie.poster_url else 'No'}")
                print(f"Description: {movie.description[:100]}..." if len(movie.description or '') > 100 else movie.description or 'N/A')
            else:
                print(f"Movie with ID {args.id} not found.")
            return 0
        
        # Build filters from args
        filters = {}
        if args.title:
            filters["title"] = args.title
        if args.genre:
            filters["genre"] = args.genre
        if args.year_from:
            filters["year_from"] = args.year_from
        if args.year_to:
            filters["year_to"] = args.year_to
        if args.rating_from:
            filters["rating_from"] = args.rating_from
        if args.rating_to:
            filters["rating_to"] = args.rating_to
        if args.filter_adult:
            filters["adult_filter"] = True
        
        # Get movies
        movies = get_all_movies(db, filters, args.order_by, args.desc)
        
        # Limit results
        if args.limit:
            movies = movies[:args.limit]
        
        # Parse columns if specified
        columns = None
        if args.columns:
            columns = [col.strip() for col in args.columns.split(",")]
        
        # Export if requested
        if args.export and args.output:
            export_movies(movies, args.export, args.output)
        else:
            # Print table
            print_movies_table(movies, columns)
        
        return 0
        
    except Exception as e:
        logger.error(f"Error: {e}")
        return 1
    finally:
        db.close()

if __name__ == "__main__":
    sys.exit(main())
