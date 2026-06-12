from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """eMsmHOppeBHr0SBygFVDiq-Tkw8_3HVrrAzFIpn-PWQ="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_eco_tips(
    request: Request,
    db: Session,
):

    query = db.query(models.EcoTips)

    eco_tips_all = query.all()
    eco_tips_all = (
        [new_data.to_dict() for new_data in eco_tips_all]
        if eco_tips_all
        else eco_tips_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"eco_tips_all": eco_tips_all},
    }
    return res


async def get_user_badges(
    request: Request,
    db: Session,
):

    query = db.query(models.UserBadges)

    user_badges_all = query.all()
    user_badges_all = (
        [new_data.to_dict() for new_data in user_badges_all]
        if user_badges_all
        else user_badges_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_badges_all": user_badges_all},
    }
    return res


async def get_user_badges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserBadges)
    query = query.filter(and_(models.UserBadges.id == id))

    user_badges_one = query.first()

    user_badges_one = (
        (
            user_badges_one.to_dict()
            if hasattr(user_badges_one, "to_dict")
            else vars(user_badges_one)
        )
        if user_badges_one
        else user_badges_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_badges_one": user_badges_one},
    }
    return res


async def post_user_badges(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserBadges,
):
    user_id: Union[int, float] = raw_data.user_id
    badge_name: str = raw_data.badge_name
    badge_icon: str = raw_data.badge_icon
    earned_at_dt: str = convert_to_datetime(raw_data.earned_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "badge_icon": badge_icon,
        "badge_name": badge_name,
        "earned_at_dt": earned_at_dt,
    }
    new_user_badges = models.UserBadges(**record_to_be_added)
    db.add(new_user_badges)
    db.commit()
    db.refresh(new_user_badges)
    user_badges_inserted_record = new_user_badges.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_badges_inserted_record": user_badges_inserted_record},
    }
    return res


async def put_user_badges_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserBadgesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    badge_name: str = raw_data.badge_name
    badge_icon: str = raw_data.badge_icon
    earned_at_dt: str = convert_to_datetime(raw_data.earned_at_dt)

    query = db.query(models.UserBadges)
    query = query.filter(and_(models.UserBadges.id == id))
    user_badges_edited_record = query.first()

    if user_badges_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "badge_icon": badge_icon,
            "badge_name": badge_name,
            "earned_at_dt": earned_at_dt,
        }.items():
            setattr(user_badges_edited_record, key, value)

        db.commit()

        db.refresh(user_badges_edited_record)

        user_badges_edited_record = (
            user_badges_edited_record.to_dict()
            if hasattr(user_badges_edited_record, "to_dict")
            else vars(user_badges_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_badges_edited_record": user_badges_edited_record},
    }
    return res


async def delete_user_badges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserBadges)
    query = query.filter(and_(models.UserBadges.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_badges_deleted = record_to_delete.to_dict()
    else:
        user_badges_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_badges_deleted": user_badges_deleted},
    }
    return res


async def get_recycling_guides(
    request: Request,
    db: Session,
):

    query = db.query(models.RecyclingGuides)

    recycling_guides_all = query.all()
    recycling_guides_all = (
        [new_data.to_dict() for new_data in recycling_guides_all]
        if recycling_guides_all
        else recycling_guides_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recycling_guides_all": recycling_guides_all},
    }
    return res


async def get_eco_streaks(
    request: Request,
    db: Session,
):

    query = db.query(models.EcoStreaks)

    eco_streaks_all = query.all()
    eco_streaks_all = (
        [new_data.to_dict() for new_data in eco_streaks_all]
        if eco_streaks_all
        else eco_streaks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"eco_streaks_all": eco_streaks_all},
    }
    return res


async def get_waste_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.WasteLogs)

    waste_logs_all = query.all()
    waste_logs_all = (
        [new_data.to_dict() for new_data in waste_logs_all]
        if waste_logs_all
        else waste_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"waste_logs_all": waste_logs_all},
    }
    return res


async def get_impact_calculations(
    request: Request,
    db: Session,
):

    query = db.query(models.ImpactCalculations)

    impact_calculations_all = query.all()
    impact_calculations_all = (
        [new_data.to_dict() for new_data in impact_calculations_all]
        if impact_calculations_all
        else impact_calculations_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"impact_calculations_all": impact_calculations_all},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def get_impact_calculations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ImpactCalculations)
    query = query.filter(and_(models.ImpactCalculations.id == id))

    impact_calculations_one = query.first()

    impact_calculations_one = (
        (
            impact_calculations_one.to_dict()
            if hasattr(impact_calculations_one, "to_dict")
            else vars(impact_calculations_one)
        )
        if impact_calculations_one
        else impact_calculations_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"impact_calculations_one": impact_calculations_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def get_eco_streaks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EcoStreaks)
    query = query.filter(and_(models.EcoStreaks.id == id))

    eco_streaks_one = query.first()

    eco_streaks_one = (
        (
            eco_streaks_one.to_dict()
            if hasattr(eco_streaks_one, "to_dict")
            else vars(eco_streaks_one)
        )
        if eco_streaks_one
        else eco_streaks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"eco_streaks_one": eco_streaks_one},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def post_eco_streaks(
    request: Request,
    db: Session,
    raw_data: schemas.PostEcoStreaks,
):
    user_id: Union[int, float] = raw_data.user_id
    current_streak: Union[int, float] = raw_data.current_streak
    longest_streak: Union[int, float] = raw_data.longest_streak
    last_activity_date: str = convert_to_datetime(raw_data.last_activity_date)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "updated_at_dt": updated_at_dt,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "last_activity_date": last_activity_date,
    }
    new_eco_streaks = models.EcoStreaks(**record_to_be_added)
    db.add(new_eco_streaks)
    db.commit()
    db.refresh(new_eco_streaks)
    eco_streaks_inserted_record = new_eco_streaks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"eco_streaks_inserted_record": eco_streaks_inserted_record},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def put_eco_streaks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEcoStreaksId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    current_streak: Union[int, float] = raw_data.current_streak
    longest_streak: Union[int, float] = raw_data.longest_streak
    last_activity_date: str = convert_to_datetime(raw_data.last_activity_date)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.EcoStreaks)
    query = query.filter(and_(models.EcoStreaks.id == id))
    eco_streaks_edited_record = query.first()

    if eco_streaks_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "updated_at_dt": updated_at_dt,
            "current_streak": current_streak,
            "longest_streak": longest_streak,
            "last_activity_date": last_activity_date,
        }.items():
            setattr(eco_streaks_edited_record, key, value)

        db.commit()

        db.refresh(eco_streaks_edited_record)

        eco_streaks_edited_record = (
            eco_streaks_edited_record.to_dict()
            if hasattr(eco_streaks_edited_record, "to_dict")
            else vars(eco_streaks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"eco_streaks_edited_record": eco_streaks_edited_record},
    }
    return res


async def get_eco_tips_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EcoTips)
    query = query.filter(and_(models.EcoTips.id == id))

    eco_tips_one = query.first()

    eco_tips_one = (
        (
            eco_tips_one.to_dict()
            if hasattr(eco_tips_one, "to_dict")
            else vars(eco_tips_one)
        )
        if eco_tips_one
        else eco_tips_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"eco_tips_one": eco_tips_one},
    }
    return res


async def post_eco_tips(
    request: Request,
    db: Session,
    raw_data: schemas.PostEcoTips,
):
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    category: str = raw_data.category
    is_saved: Union[int, float] = raw_data.is_saved
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "user_id": user_id,
        "category": category,
        "is_saved": is_saved,
        "created_at_dt": created_at_dt,
    }
    new_eco_tips = models.EcoTips(**record_to_be_added)
    db.add(new_eco_tips)
    db.commit()
    db.refresh(new_eco_tips)
    eco_tips_inserted_record = new_eco_tips.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"eco_tips_inserted_record": eco_tips_inserted_record},
    }
    return res


async def put_eco_tips_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEcoTipsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    category: str = raw_data.category
    is_saved: Union[int, float] = raw_data.is_saved
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.EcoTips)
    query = query.filter(and_(models.EcoTips.id == id))
    eco_tips_edited_record = query.first()

    if eco_tips_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "user_id": user_id,
            "category": category,
            "is_saved": is_saved,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(eco_tips_edited_record, key, value)

        db.commit()

        db.refresh(eco_tips_edited_record)

        eco_tips_edited_record = (
            eco_tips_edited_record.to_dict()
            if hasattr(eco_tips_edited_record, "to_dict")
            else vars(eco_tips_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"eco_tips_edited_record": eco_tips_edited_record},
    }
    return res


async def delete_eco_tips_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EcoTips)
    query = query.filter(and_(models.EcoTips.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        eco_tips_deleted = record_to_delete.to_dict()
    else:
        eco_tips_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"eco_tips_deleted": eco_tips_deleted},
    }
    return res


async def get_recycling_guides_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RecyclingGuides)
    query = query.filter(and_(models.RecyclingGuides.id == id))

    recycling_guides_one = query.first()

    recycling_guides_one = (
        (
            recycling_guides_one.to_dict()
            if hasattr(recycling_guides_one, "to_dict")
            else vars(recycling_guides_one)
        )
        if recycling_guides_one
        else recycling_guides_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recycling_guides_one": recycling_guides_one},
    }
    return res


async def post_recycling_guides(
    request: Request,
    db: Session,
    raw_data: schemas.PostRecyclingGuides,
):
    material_name: str = raw_data.material_name
    material_category: str = raw_data.material_category
    bin_color: str = raw_data.bin_color
    instructions: str = raw_data.instructions
    is_recyclable: Union[int, float] = raw_data.is_recyclable
    eco_fact: str = raw_data.eco_fact
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "eco_fact": eco_fact,
        "bin_color": bin_color,
        "instructions": instructions,
        "created_at_dt": created_at_dt,
        "is_recyclable": is_recyclable,
        "material_name": material_name,
        "updated_at_dt": updated_at_dt,
        "material_category": material_category,
    }
    new_recycling_guides = models.RecyclingGuides(**record_to_be_added)
    db.add(new_recycling_guides)
    db.commit()
    db.refresh(new_recycling_guides)
    recycling_guides_inserted_record = new_recycling_guides.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recycling_guides_inserted_record": recycling_guides_inserted_record},
    }
    return res


async def put_recycling_guides_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRecyclingGuidesId,
):
    id: str = raw_data.id
    material_name: str = raw_data.material_name
    material_category: str = raw_data.material_category
    bin_color: str = raw_data.bin_color
    instructions: str = raw_data.instructions
    is_recyclable: Union[int, float] = raw_data.is_recyclable
    eco_fact: str = raw_data.eco_fact
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.RecyclingGuides)
    query = query.filter(and_(models.RecyclingGuides.id == id))
    recycling_guides_edited_record = query.first()

    if recycling_guides_edited_record:
        for key, value in {
            "id": id,
            "eco_fact": eco_fact,
            "bin_color": bin_color,
            "instructions": instructions,
            "created_at_dt": created_at_dt,
            "is_recyclable": is_recyclable,
            "material_name": material_name,
            "updated_at_dt": updated_at_dt,
            "material_category": material_category,
        }.items():
            setattr(recycling_guides_edited_record, key, value)

        db.commit()

        db.refresh(recycling_guides_edited_record)

        recycling_guides_edited_record = (
            recycling_guides_edited_record.to_dict()
            if hasattr(recycling_guides_edited_record, "to_dict")
            else vars(recycling_guides_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recycling_guides_edited_record": recycling_guides_edited_record},
    }
    return res


async def delete_recycling_guides_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RecyclingGuides)
    query = query.filter(and_(models.RecyclingGuides.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        recycling_guides_deleted = record_to_delete.to_dict()
    else:
        recycling_guides_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recycling_guides_deleted": recycling_guides_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """eMsmHOppeBHr0SBygFVDiq-Tkw8_3HVrrAzFIpn-PWQ="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_waste_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WasteLogs)
    query = query.filter(and_(models.WasteLogs.id == id))

    waste_logs_one = query.first()

    waste_logs_one = (
        (
            waste_logs_one.to_dict()
            if hasattr(waste_logs_one, "to_dict")
            else vars(waste_logs_one)
        )
        if waste_logs_one
        else waste_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"waste_logs_one": waste_logs_one},
    }
    return res


async def post_waste_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostWasteLogs,
):
    user_id: Union[int, float] = raw_data.user_id
    waste_type: str = raw_data.waste_type
    quantity_kg: float = raw_data.quantity_kg
    points_earned: Union[int, float] = raw_data.points_earned
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "waste_type": waste_type,
        "quantity_kg": quantity_kg,
        "created_at_dt": created_at_dt,
        "points_earned": points_earned,
    }
    new_waste_logs = models.WasteLogs(**record_to_be_added)
    db.add(new_waste_logs)
    db.commit()
    db.refresh(new_waste_logs)
    waste_logs_inserted_record = new_waste_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"waste_logs_inserted_record": waste_logs_inserted_record},
    }
    return res


async def put_waste_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWasteLogsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    waste_type: str = raw_data.waste_type
    quantity_kg: float = raw_data.quantity_kg
    points_earned: Union[int, float] = raw_data.points_earned
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.WasteLogs)
    query = query.filter(and_(models.WasteLogs.id == id))
    waste_logs_edited_record = query.first()

    if waste_logs_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "waste_type": waste_type,
            "quantity_kg": quantity_kg,
            "created_at_dt": created_at_dt,
            "points_earned": points_earned,
        }.items():
            setattr(waste_logs_edited_record, key, value)

        db.commit()

        db.refresh(waste_logs_edited_record)

        waste_logs_edited_record = (
            waste_logs_edited_record.to_dict()
            if hasattr(waste_logs_edited_record, "to_dict")
            else vars(waste_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"waste_logs_edited_record": waste_logs_edited_record},
    }
    return res


async def delete_waste_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WasteLogs)
    query = query.filter(and_(models.WasteLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        waste_logs_deleted = record_to_delete.to_dict()
    else:
        waste_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"waste_logs_deleted": waste_logs_deleted},
    }
    return res


async def post_impact_calculations(
    request: Request,
    db: Session,
    raw_data: schemas.PostImpactCalculations,
):
    user_id: Union[int, float] = raw_data.user_id
    calculation_type: str = raw_data.calculation_type
    input_value: float = raw_data.input_value
    input_unit: str = raw_data.input_unit
    result_value: float = raw_data.result_value
    result_unit: str = raw_data.result_unit
    calculated_at_dt: str = convert_to_datetime(raw_data.calculated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "input_unit": input_unit,
        "input_value": input_value,
        "result_unit": result_unit,
        "result_value": result_value,
        "calculated_at_dt": calculated_at_dt,
        "calculation_type": calculation_type,
    }
    new_impact_calculations = models.ImpactCalculations(**record_to_be_added)
    db.add(new_impact_calculations)
    db.commit()
    db.refresh(new_impact_calculations)
    impact_calculations_inserted_record = new_impact_calculations.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "impact_calculations_inserted_record": impact_calculations_inserted_record
        },
    }
    return res


async def put_impact_calculations_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutImpactCalculationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    calculation_type: str = raw_data.calculation_type
    input_value: float = raw_data.input_value
    input_unit: str = raw_data.input_unit
    result_value: float = raw_data.result_value
    result_unit: str = raw_data.result_unit
    calculated_at_dt: str = convert_to_datetime(raw_data.calculated_at_dt)

    query = db.query(models.ImpactCalculations)
    query = query.filter(and_(models.ImpactCalculations.id == id))
    impact_calculations_edited_record = query.first()

    if impact_calculations_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "input_unit": input_unit,
            "input_value": input_value,
            "result_unit": result_unit,
            "result_value": result_value,
            "calculated_at_dt": calculated_at_dt,
            "calculation_type": calculation_type,
        }.items():
            setattr(impact_calculations_edited_record, key, value)

        db.commit()

        db.refresh(impact_calculations_edited_record)

        impact_calculations_edited_record = (
            impact_calculations_edited_record.to_dict()
            if hasattr(impact_calculations_edited_record, "to_dict")
            else vars(impact_calculations_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "impact_calculations_edited_record": impact_calculations_edited_record
        },
    }
    return res


async def delete_impact_calculations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ImpactCalculations)
    query = query.filter(and_(models.ImpactCalculations.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        impact_calculations_deleted = record_to_delete.to_dict()
    else:
        impact_calculations_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"impact_calculations_deleted": impact_calculations_deleted},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    username: str = raw_data.username
    eco_points: Union[int, float] = raw_data.eco_points
    level: Union[int, float] = raw_data.level
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "level": level,
        "user_id": user_id,
        "username": username,
        "eco_points": eco_points,
        "created_at_dt": created_at_dt,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    username: str = raw_data.username
    eco_points: Union[int, float] = raw_data.eco_points
    level: Union[int, float] = raw_data.level
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "level": level,
            "user_id": user_id,
            "username": username,
            "eco_points": eco_points,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def delete_eco_streaks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EcoStreaks)
    query = query.filter(and_(models.EcoStreaks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        eco_streaks_deleted = record_to_delete.to_dict()
    else:
        eco_streaks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"eco_streaks_deleted": eco_streaks_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJhbGlnYXRpc2FkaHZpbmkxNDNAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiN2E4NzU3YzgyNGFlNDhkMWI5OGEyZTM5YzliYTlkMGMiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAic2FkaHZpbmlhbGlnYXRpIiwgInNpZ251cF9xdWVzdGlvbiI6IDAsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzgxODQ1ODcxLCAiZXhwaXJ5X3RpbWUiOiAxNzgxODQ1ODcxfROz1rN4o7LM9FTsZSBI0Y1fWq4k6n3yjCoh8PNCsBiOgWD9azRxf7-5L9opa53QI1hK1cJTWUJ5lw2esOlPIwI",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_65ac3ec0323a4141aa6404e87087f70d",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """eMsmHOppeBHr0SBygFVDiq-Tkw8_3HVrrAzFIpn-PWQ=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res
