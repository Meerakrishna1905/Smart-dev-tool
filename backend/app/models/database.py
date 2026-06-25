from datetime import datetime
from typing import List, Optional, Any
from sqlalchemy import ForeignKey, DateTime, Text, String, JSON, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from app.database.base_class import Base


class APIDocumentation(Base):
    __tablename__ = "api_documentations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    url: Mapped[str] = mapped_column(String(2048), unique=True, index=True, nullable=False)
    title: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    raw_content: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    processed_content: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # Relationships
    endpoints: Mapped[List["Endpoint"]] = relationship(
        "Endpoint", back_populates="api_documentation", cascade="all, delete-orphan"
    )
    sdk_recommendations: Mapped[List["SDKRecommendation"]] = relationship(
        "SDKRecommendation", back_populates="api_documentation", cascade="all, delete-orphan"
    )
    generated_wrappers: Mapped[List["GeneratedWrapper"]] = relationship(
        "GeneratedWrapper", back_populates="api_documentation", cascade="all, delete-orphan"
    )


class Endpoint(Base):
    __tablename__ = "endpoints"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    api_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("api_documentations.id", ondelete="CASCADE"), nullable=False
    )
    path: Mapped[str] = mapped_column(String(2048), nullable=False)
    method: Mapped[str] = mapped_column(String(16), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Store schemas as JSON objects
    request_schema: Mapped[Optional[Any]] = mapped_column(JSON, nullable=True)
    response_schema: Mapped[Optional[Any]] = mapped_column(JSON, nullable=True)

    # Relationships
    api_documentation: Mapped["APIDocumentation"] = relationship(
        "APIDocumentation", back_populates="endpoints"
    )


class SDKRecommendation(Base):
    __tablename__ = "sdk_recommendations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    api_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("api_documentations.id", ondelete="CASCADE"), nullable=False
    )
    sdk_name: Mapped[str] = mapped_column(String(256), nullable=False)
    sdk_language: Mapped[str] = mapped_column(String(64), nullable=False)
    installation_command: Mapped[str] = mapped_column(String(512), nullable=False)

    # Relationships
    api_documentation: Mapped["APIDocumentation"] = relationship(
        "APIDocumentation", back_populates="sdk_recommendations"
    )


class GeneratedWrapper(Base):
    __tablename__ = "generated_wrappers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    api_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("api_documentations.id", ondelete="CASCADE"), nullable=False
    )
    language: Mapped[str] = mapped_column(String(64), nullable=False)
    generated_code: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # Relationships
    api_documentation: Mapped["APIDocumentation"] = relationship(
        "APIDocumentation", back_populates="generated_wrappers"
    )
