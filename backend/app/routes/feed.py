"""
Feed routes
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import User, Post
from app.schemas import FeedResponse

router = APIRouter()


@router.get("/public", response_model=FeedResponse)
def get_public_feed(
    skip: int = 0,
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Get public feed (all posts, ordered by newest)
    """
    
    try:
        posts = db.query(Post).order_by(
            Post.created_at.desc()
        ).offset(skip).limit(limit).all()
        
        return {
            "posts": posts,
            "count": len(posts)
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error getting public feed: {str(e)}"
        )


@router.get("/{user_id}", response_model=FeedResponse)
def get_user_feed(
    user_id: int,
    skip: int = 0,
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get the logged-in user's news feed (posts from friends and own posts)
    """
    
    try:
        if user_id != current_user.id:
            raise HTTPException(
                status_code=403,
                detail="Not authorized to view this feed"
            )

        user = current_user
        
        # Get friend IDs
        friend_ids = [friend.id for friend in user.friends]
        
        # Include user's own posts
        friend_ids.append(user_id)
        
        # Get posts from friends and user
        posts = db.query(Post).filter(
            Post.user_id.in_(friend_ids)
        ).order_by(Post.created_at.desc()).offset(skip).limit(limit).all()
        
        return {
            "posts": posts,
            "count": len(posts)
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error getting feed: {str(e)}"
        )
