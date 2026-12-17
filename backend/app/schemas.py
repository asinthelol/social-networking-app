"""
Social networking app schemas
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, ConfigDict, Field


# User Schemas
class UserBase(BaseModel):
    """Base user schema"""
    username: str = Field(..., description="Unique username")
    full_name: str = Field(..., description="User's full name")
    bio: Optional[str] = Field(None, description="User biography")
    profile_picture: Optional[str] = Field(None, description="Profile picture URL")


class UserCreate(UserBase):
    """Schema for creating new users"""
    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., min_length=8, max_length=128, description="Plaintext password (hashed before storage)")


class UserLogin(BaseModel):
    """Schema for logging in"""
    username: str = Field(..., description="Username")
    password: str = Field(..., max_length=128, description="Plaintext password")


class LoginResponse(BaseModel):
    """Schema for a successful login"""
    access_token: str
    token_type: str = "bearer"
    user: "CurrentUserResponse"


class UserUpdate(BaseModel):
    """Schema for updating user information"""
    username: Optional[str] = Field(None, description="Unique username")
    email: Optional[EmailStr] = Field(None, description="User email address")
    full_name: Optional[str] = Field(None, description="User's full name")
    bio: Optional[str] = Field(None, description="User biography")
    profile_picture: Optional[str] = Field(None, description="Profile picture URL")


class UserResponse(UserBase):
    """Schema for user responses"""
    id: int
    is_admin: bool = Field(False, description="Whether user has admin privileges")
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CurrentUserResponse(UserResponse):
    """Logged-in user's own account (private data incl)."""
    email: EmailStr = Field(..., description="User email address")


class UserWithFriends(UserResponse):
    """Schema for user with friends list"""
    friends: List['UserResponse'] = []

    model_config = ConfigDict(from_attributes=True)


# Post Schemas
class PostBase(BaseModel):
    """Base post schema"""
    content: str = Field(..., description="Post content")
    image_url: Optional[str] = Field(None, description="Optional image URL")


class PostCreate(PostBase):
    """Schema for creating new posts (author is the logged-in user)"""
    pass


class PostUpdate(BaseModel):
    """Schema for updating posts"""
    content: Optional[str] = Field(None, description="Post content")
    image_url: Optional[str] = Field(None, description="Optional image URL")


class PostResponse(PostBase):
    """Schema for post responses"""
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime
    author: UserResponse

    model_config = ConfigDict(from_attributes=True)


# Comment Schemas
class CommentBase(BaseModel):
    """Base comment schema"""
    content: str = Field(..., description="Comment content")


class CommentCreate(CommentBase):
    """Schema for creating new comments (author is the logged-in user)"""
    post_id: int = Field(..., description="Post ID being commented on")


class CommentResponse(CommentBase):
    """Schema for comment responses"""
    id: int
    user_id: int
    post_id: int
    created_at: datetime
    author: UserResponse

    model_config = ConfigDict(from_attributes=True)


class PostWithComments(PostResponse):
    """Schema for post with comments"""
    comments: List[CommentResponse] = []

    model_config = ConfigDict(from_attributes=True)


# Friend Schemas
class FriendRequest(BaseModel):
    """Schema for friend requests (the other side is the logged-in user)"""
    friend_id: int = Field(..., description="User ID to befriend")


# Feed / Search Schemas
class FeedResponse(BaseModel):
    """Schema for feed responses"""
    posts: List[PostResponse]
    count: int


class UserSearchResponse(BaseModel):
    """Schema for user search results"""
    results: List[UserResponse]
    count: int


class PostSearchResponse(BaseModel):
    """Schema for post search results"""
    results: List[PostResponse]
    count: int


class SearchAllResponse(BaseModel):
    """Schema for combined search results"""
    users: Optional[List[UserResponse]] = None
    posts: Optional[List[PostResponse]] = None


LoginResponse.model_rebuild()
