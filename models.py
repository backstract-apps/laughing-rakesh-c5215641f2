from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class EcoStreaks(Base):
    __tablename__ = "eco_streaks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    current_streak = Column(Integer, nullable=True)
    longest_streak = Column(Integer, nullable=True)
    last_activity_date = Column(String, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class EcoTips(Base):
    __tablename__ = "eco_tips"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    title = Column(String)
    category = Column(String)
    is_saved = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ImpactCalculations(Base):
    __tablename__ = "impact_calculations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    calculation_type = Column(String)
    input_value = Column(Float)
    input_unit = Column(String)
    result_value = Column(Float)
    result_unit = Column(String)
    calculated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    username = Column(String)
    eco_points = Column(Integer, nullable=True)
    level = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class RecyclingGuides(Base):
    __tablename__ = "recycling_guides"

    id = Column(Integer, primary_key=True, autoincrement=True)
    material_name = Column(String)
    material_category = Column(String)
    bin_color = Column(String, nullable=True)
    instructions = Column(String)
    is_recyclable = Column(Integer)
    eco_fact = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserBadges(Base):
    __tablename__ = "user_badges"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    badge_name = Column(String)
    badge_icon = Column(String, nullable=True)
    earned_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class WasteLogs(Base):
    __tablename__ = "waste_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    waste_type = Column(String)
    quantity_kg = Column(Float)
    points_earned = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


