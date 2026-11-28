from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Float, func
from sqlalchemy.orm import relationship
from .database import Base
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    analyses = relationship("Analysis", back_populates="user", cascade="all, delete-orphan")
class Analysis(Base):
    __tablename__ = "analyses"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    repo_url = Column(String(500), nullable=False)
    repo_full_name = Column(String(255), nullable=False)
    stars = Column(Integer, default=0)
    forks = Column(Integer, default=0)
    issues_count = Column(Integer, default=0)
    contributors_count = Column(Integer, default=0)
    active_commit_authors = Column(Integer, default=0)
    top1_share = Column(Float, default=0)
    hhi = Column(Float, default=0)
    releases_count = Column(Integer, default=0)
    average_release_gap = Column(Float, nullable=True)
    description = Column(Text, nullable=True)
    default_branch = Column(String(255), nullable=True)
    language = Column(String(100), nullable=True)
    license_name = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    payload_json = Column(Text, nullable=True)
    user = relationship("User", back_populates="analyses")
