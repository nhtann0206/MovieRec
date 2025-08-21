#!/usr/bin/env python3
"""
Script to list all users in the database with filtering options.
"""
import os
import sys
import logging
import argparse
from pathlib import Path
from typing import List, Optional
from tabulate import tabulate  # pip install tabulate if needed

# Add project root to path
project_root = Path(__file__).resolve().parent.parent
sys.path.append(str(project_root))

# Import database components
from backend.config.settings import settings
from backend.database.connection import SessionLocal
from backend.database.models import User

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

def list_users(pattern: Optional[str] = None, limit: int = 100) -> List[dict]:
    """
    List users from the database with optional filtering
    
    Args:
        pattern: Optional search pattern for username or email
        limit: Maximum number of users to return
        
    Returns:
        List of user data dictionaries
    """
    try:
        db = SessionLocal()
        
        query = db.query(User)
        
        # Apply filter if pattern is provided
        if pattern:
            query = query.filter(
                (User.username.ilike(f"%{pattern}%")) | 
                (User.email.ilike(f"%{pattern}%"))
            )
        
        # Apply limit and execute query
        users = query.limit(limit).all()
        
        # Format results
        results = []
        for user in users:
            user_dict = {
                "user_id": user.user_id,
                "username": user.username,
                "email": user.email,
                "created_at": user.created_at.strftime("%Y-%m-%d %H:%M:%S") if user.created_at else "N/A"
            }
            
            # Check if is_admin attribute exists
            if hasattr(user, 'is_admin'):
                user_dict["is_admin"] = user.is_admin
                
            results.append(user_dict)
            
        return results
        
    except Exception as e:
        logger.error(f"Error listing users: {e}")
        return []
    finally:
        db.close()

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description="List users in the database")
    parser.add_argument("--pattern", help="Search pattern for username or email")
    parser.add_argument("--limit", type=int, default=100, help="Maximum number of users to return")
    parser.add_argument("--format", choices=["table", "json", "csv"], default="table", help="Output format")
    args = parser.parse_args()
    
    users = list_users(pattern=args.pattern, limit=args.limit)
    
    if not users:
        print("No users found in the database.")
        return 1
        
    # Display user count
    print(f"Found {len(users)} user(s)")
    
    if args.format == "json":
        import json
        print(json.dumps(users, indent=2))
    elif args.format == "csv":
        import csv
        import sys
        
        fieldnames = users[0].keys()
        writer = csv.DictWriter(sys.stdout, fieldnames=fieldnames)
        writer.writeheader()
        for user in users:
            writer.writerow(user)
    else:  # table format (default)
        print(tabulate(users, headers="keys", tablefmt="grid"))
        
    return 0

if __name__ == "__main__":
    sys.exit(main())
