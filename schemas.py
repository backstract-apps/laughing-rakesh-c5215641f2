from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class EcoStreaks(BaseModel):
    user_id: int
    current_streak: Optional[Union[int, float]]=None
    longest_streak: Optional[Union[int, float]]=None
    last_activity_date: Optional[str]=None
    updated_at_dt: Optional[Any]=None


class ReadEcoStreaks(BaseModel):
    user_id: int
    current_streak: Optional[Union[int, float]]=None
    longest_streak: Optional[Union[int, float]]=None
    last_activity_date: Optional[str]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class EcoTips(BaseModel):
    user_id: int
    title: str
    category: str
    is_saved: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadEcoTips(BaseModel):
    user_id: int
    title: str
    category: str
    is_saved: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ImpactCalculations(BaseModel):
    user_id: int
    calculation_type: str
    input_value: float
    input_unit: str
    result_value: float
    result_unit: str
    calculated_at_dt: Optional[Any]=None


class ReadImpactCalculations(BaseModel):
    user_id: int
    calculation_type: str
    input_value: float
    input_unit: str
    result_value: float
    result_unit: str
    calculated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    username: str
    eco_points: Optional[Union[int, float]]=None
    level: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    username: str
    eco_points: Optional[Union[int, float]]=None
    level: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class RecyclingGuides(BaseModel):
    material_name: str
    material_category: str
    bin_color: Optional[str]=None
    instructions: str
    is_recyclable: int
    eco_fact: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadRecyclingGuides(BaseModel):
    material_name: str
    material_category: str
    bin_color: Optional[str]=None
    instructions: str
    is_recyclable: int
    eco_fact: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserBadges(BaseModel):
    user_id: int
    badge_name: str
    badge_icon: Optional[str]=None
    earned_at_dt: Optional[Any]=None


class ReadUserBadges(BaseModel):
    user_id: int
    badge_name: str
    badge_icon: Optional[str]=None
    earned_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class WasteLogs(BaseModel):
    user_id: int
    waste_type: str
    quantity_kg: float
    points_earned: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadWasteLogs(BaseModel):
    user_id: int
    waste_type: str
    quantity_kg: float
    points_earned: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostUserBadges(BaseModel):
    user_id: int = Field(...)
    badge_name: str = Field(..., max_length=100)
    badge_icon: Optional[str]=None
    earned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserBadgesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    badge_name: str = Field(..., max_length=100)
    badge_icon: Optional[str]=None
    earned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostEcoStreaks(BaseModel):
    user_id: Union[int, float] = Field(...)
    current_streak: Optional[Union[int, float]]=None
    longest_streak: Optional[Union[int, float]]=None
    last_activity_date: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutEcoStreaksId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    current_streak: Optional[Union[int, float]]=None
    longest_streak: Optional[Union[int, float]]=None
    last_activity_date: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostEcoTips(BaseModel):
    user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=150)
    category: str = Field(..., max_length=50)
    is_saved: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutEcoTipsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=150)
    category: str = Field(..., max_length=50)
    is_saved: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRecyclingGuides(BaseModel):
    material_name: str = Field(..., max_length=100)
    material_category: str = Field(..., max_length=50)
    bin_color: Optional[str]=None
    instructions: str = Field(..., max_length=100)
    is_recyclable: Union[int, float] = Field(...)
    eco_fact: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRecyclingGuidesId(BaseModel):
    id: str = Field(..., max_length=100)
    material_name: str = Field(..., max_length=100)
    material_category: str = Field(..., max_length=50)
    bin_color: Optional[str]=None
    instructions: str = Field(..., max_length=100)
    is_recyclable: Union[int, float] = Field(...)
    eco_fact: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostWasteLogs(BaseModel):
    user_id: Union[int, float] = Field(...)
    waste_type: str = Field(..., max_length=50)
    quantity_kg: Any = Field(...)
    points_earned: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWasteLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    waste_type: str = Field(..., max_length=50)
    quantity_kg: Any = Field(...)
    points_earned: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostImpactCalculations(BaseModel):
    user_id: Union[int, float] = Field(...)
    calculation_type: str = Field(..., max_length=50)
    input_value: Any = Field(...)
    input_unit: str = Field(..., max_length=20)
    result_value: Any = Field(...)
    result_unit: str = Field(..., max_length=30)
    calculated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutImpactCalculationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    calculation_type: str = Field(..., max_length=50)
    input_value: Any = Field(...)
    input_unit: str = Field(..., max_length=20)
    result_value: Any = Field(...)
    result_unit: str = Field(..., max_length=30)
    calculated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    username: str = Field(..., max_length=100)
    eco_points: Optional[Union[int, float]]=None
    level: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    username: str = Field(..., max_length=100)
    eco_points: Optional[Union[int, float]]=None
    level: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetUserBadgesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserBadgesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetImpactCalculationsIdQueryParams(BaseModel):
    """Query parameter validation for get_impact_calculations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetEcoStreaksIdQueryParams(BaseModel):
    """Query parameter validation for get_eco_streaks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetEcoTipsIdQueryParams(BaseModel):
    """Query parameter validation for get_eco_tips_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteEcoTipsIdQueryParams(BaseModel):
    """Query parameter validation for delete_eco_tips_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRecyclingGuidesIdQueryParams(BaseModel):
    """Query parameter validation for get_recycling_guides_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRecyclingGuidesIdQueryParams(BaseModel):
    """Query parameter validation for delete_recycling_guides_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWasteLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_waste_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWasteLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_waste_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteImpactCalculationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_impact_calculations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteEcoStreaksIdQueryParams(BaseModel):
    """Query parameter validation for delete_eco_streaks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
