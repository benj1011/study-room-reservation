"""FastAPI endpoints using the PostgreSQL persistence layer from main."""

from contextlib import asynccontextmanager
from datetime import timedelta, datetime, timezone
import logging
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import AwareDatetime
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session, selectinload

from src.database import create_db_engine, create_session_factory
from src import models
from src.queue_policy import active_request, queue_details
from src.models import ApprovalStatus, Reservation, ReservationState, Room, User
from src.schemas import (
    ApprovalDecision, ReservationCreate, ReservationRead, RoomCreate, RoomRead, UserCreate, UserRead,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    engine = create_db_engine()
    app.state.session_factory = create_session_factory(engine)
    try:
        yield
    finally:
        engine.dispose()


app = FastAPI(title="Study Room Reservation API", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5001", "http://localhost:5001"],
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["Content-Type", "X-User-Id"],
)


def get_db(request: Request):
    with request.app.state.session_factory() as db:
        try:
            yield db
        except SQLAlchemyError as exc:
            # Do not log SQL parameters, connection URLs, or user payloads.
            logging.getLogger("uvicorn.error").error(
                "database_failure time=%s component=get_db method=%s error=%s outcome=request_failed",
                datetime.now(timezone.utc).isoformat(), request.method, type(exc).__name__,
            )
            db.rollback()
            raise HTTPException(500, "Database operation failed") from None
        except Exception:
            db.rollback()
            raise


DB = Annotated[Session, Depends(get_db)]


def save(db: Session, record):
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "Data conflicts with database constraints") from exc
    db.refresh(record)
    return record


def require_reservation(db: Session, reservation_id: int):
    reservation = db.get(Reservation, reservation_id)
    if reservation is None:
        raise HTTPException(404, "Reservation not found")
    return reservation


@app.get("/")
def root():
    return {"message": "Study Room Reservation API is running"}


@app.get("/users", response_model=list[UserRead])
def get_users(db: DB):
    return db.scalars(select(User).order_by(User.id)).all()


@app.post("/users", response_model=UserRead, status_code=201)
def create_user(payload: UserCreate, db: DB):
    user = User(**payload.model_dump())
    db.add(user)
    return save(db, user)


@app.get("/rooms", response_model=list[RoomRead])
def get_rooms(db: DB):
    return db.scalars(select(Room).order_by(Room.id)).all()


@app.post("/rooms", response_model=RoomRead, status_code=201)
def create_room(payload: RoomCreate, db: DB):
    if payload.approver_user_id is not None and db.get(User, payload.approver_user_id) is None:
        raise HTTPException(404, "Approver not found")
    room = Room(**payload.model_dump())
    db.add(room)
    return save(db, room)


@app.get("/rooms/available", response_model=list[RoomRead])
def get_available_rooms(
    db: DB,
    start_time: AwareDatetime,
    end_time: AwareDatetime,
    people: Annotated[int, Query(gt=0)] = 1,
):
    if end_time <= start_time:
        raise HTTPException(422, "End time must be after start time")
    conflict = select(Reservation.id).where(
        Reservation.room_id == Room.id,
        Reservation.state == ReservationState.CONFIRMED,
        Reservation.start_time < end_time,
        Reservation.end_time > start_time,
    ).exists()
    return db.scalars(
        select(Room).where(Room.capacity >= people, ~conflict).order_by(Room.id)
    ).all()


@app.get("/reservations", response_model=list[ReservationRead])
def get_reservations(db: DB, user_id: Annotated[int | None, Query(gt=0)] = None):
    query = (
        select(Reservation)
        .options(selectinload(Reservation.room))
        .order_by(Reservation.id)
    )
    if user_id is not None:
        query = query.where(Reservation.user_id == user_id)
    return reservation_views(db, db.scalars(query).all())


@app.get("/reservations/{reservation_id}", response_model=ReservationRead)
def get_reservation(reservation_id: int, db: DB):
    reservation = db.scalar(
        select(Reservation)
        .options(selectinload(Reservation.room))
        .where(Reservation.id == reservation_id)
    )
    if reservation is None:
        raise HTTPException(404, "Reservation not found")
    return reservation_views(db, [reservation])[0]


@app.post("/reservations", response_model=ReservationRead, status_code=201)
def create_reservation(payload: ReservationCreate, db: DB):
    if db.get(User, payload.user_id) is None:
        raise HTTPException(404, "User not found")
    room = lock_room(db, payload.room_id)
    now = models.utc_now()
    if payload.start_time <= now:
        raise HTTPException(422, "Choose a future time.")
    if payload.number_of_people > room.capacity:
        raise HTTPException(422, f"Room capacity is {room.capacity} people")
    candidates = overlapping_reservations(db, room.id, payload.start_time, payload.end_time)
    if any(r.state == ReservationState.CONFIRMED for r in candidates):
        raise HTTPException(409, {"code": "ROOM_BOOKED", "message": "Room already booked. Choose another time."})
    if any(active_request(r, room, now) for r in candidates) and not payload.join_queue:
        raise HTTPException(409, {
            "code": "QUEUE_REQUIRED",
            "message": "Another request exists. Join the queue? Yours is cancelled if an earlier request is confirmed.",
        })
    approval_fields = {}
    if room.requires_approval:
        approval_fields = {
            "approval_decision": ApprovalStatus.PENDING,
            "approval_deadline": min(now + timedelta(hours=24), payload.start_time),
        }
    # Allocate the ID only after the Room lock: IDs define acceptance order per room.
    reservation = Reservation(**payload.model_dump(exclude={"join_queue"}),
                              state=ReservationState.DRAFT, **approval_fields)
    db.add(reservation)
    return reservation_views(db, [save(db, reservation)])[0]


def overlapping_reservations(db, room_id, start, end):
    return db.scalars(select(Reservation).where(
        Reservation.room_id == room_id,
        Reservation.state != ReservationState.CANCELLED,
        Reservation.start_time < end,
        Reservation.end_time > start,
    ).order_by(Reservation.id)).all()


def reservation_views(db, reservations):
    """One additional query for queue context; never expose other users' details."""
    if not reservations:
        return []
    room_ids = {r.room_id for r in reservations}
    candidates = db.scalars(select(Reservation).where(
        Reservation.room_id.in_(room_ids), Reservation.state != ReservationState.CANCELLED,
    )).all()
    now = models.utc_now()
    results = []
    for reservation in reservations:
        status, ahead = queue_details(reservation, reservation.room, candidates, now)
        # Response-only attributes: queue status is derived, not a second lifecycle.
        reservation.queue_status = status
        reservation.queue_ahead = ahead
        results.append(ReservationRead.model_validate(reservation))
    return results


def lock_room(db: Session, room_id: int):
    room = db.scalar(select(Room).where(Room.id == room_id).with_for_update())
    if room is None:
        raise HTTPException(404, "Room not found")
    return room


def lock_reservation_room(db: Session, reservation_id: int):
    reservation = require_reservation(db, reservation_id)
    # All state transitions lock the same room first. PostgreSQL's default
    # READ COMMITTED isolation lets the next query see the preceding commit.
    room = lock_room(db, reservation.room_id)
    # The reservation may have changed while this request waited for the lock.
    db.refresh(reservation)
    return reservation, room


@app.post("/reservations/{reservation_id}/confirm", response_model=ReservationRead)
def confirm_reservation(reservation_id: int, db: DB):
    reservation, room = lock_reservation_room(db, reservation_id)
    if reservation.state != ReservationState.DRAFT:
        raise HTTPException(409, "Only DRAFT reservations can be confirmed")
    now = models.utc_now()
    if reservation.start_time <= now:
        raise HTTPException(409, "Request expired.")
    if reservation.effective_approval_status(now) not in (
        ApprovalStatus.NOT_REQUIRED, ApprovalStatus.APPROVED,
    ):
        raise HTTPException(409, "Reservation requires a valid approval before confirmation")
    if reservation.number_of_people > room.capacity:
        raise HTTPException(422, f"Room capacity is {room.capacity} people")
    candidates = overlapping_reservations(db, room.id, reservation.start_time, reservation.end_time)
    if any(r.state == ReservationState.CONFIRMED for r in candidates):
        raise HTTPException(409, "Room already booked.")
    if any(r.id < reservation.id and active_request(r, room, now) for r in candidates):
        raise HTTPException(409, "An earlier request is waiting.")
    reservation.state = ReservationState.CONFIRMED
    # Both winner and overlapping drafts change in this one locked transaction.
    for waiting in candidates:
        if waiting.id != reservation.id and waiting.state == ReservationState.DRAFT:
            waiting.state = ReservationState.CANCELLED
            waiting.cancellation_reason = "Another request confirmed."
    return reservation_views(db, [save(db, reservation)])[0]



@app.post("/reservations/{reservation_id}/cancel", response_model=ReservationRead)
@app.patch("/reservations/{reservation_id}/cancel", response_model=ReservationRead, include_in_schema=False)
def cancel_reservation(reservation_id: int, db: DB):
    reservation, _ = lock_reservation_room(db, reservation_id)
    if reservation.state == ReservationState.CANCELLED:
        raise HTTPException(409, "Reservation is already cancelled")
    reservation.state = ReservationState.CANCELLED
    reservation.cancellation_reason = "Cancelled by user."
    return reservation_views(db, [save(db, reservation)])[0]


@app.post("/reservations/{reservation_id}/approve", response_model=ReservationRead)
def approve_reservation(
    reservation_id: int,
    payload: ApprovalDecision,
    db: DB,
    actor_id: Annotated[int | None, Header(alias="X-User-Id", gt=0)] = None,
):
    """Record one assigned approver's decision; this never allocates the room.

    X-User-Id is a trusted demo identity assertion, not production authentication.
    """
    if actor_id is None:
        raise HTTPException(401, "Demo identity X-User-Id is required")
    reservation, room = lock_reservation_room(db, reservation_id)
    if db.get(User, actor_id) is None or actor_id != room.approver_user_id:
        raise HTTPException(403, "User is not the assigned approver for this room")
    now = models.utc_now()  # Evaluate after any wait for the room lock.
    if (reservation.state != ReservationState.DRAFT
            or reservation.effective_approval_status(now) != ApprovalStatus.PENDING):
        raise HTTPException(409, "Only an unexpired pending DRAFT can receive an approval decision")
    reservation.approval_decision = ApprovalStatus(payload.decision)
    reservation.decided_by = actor_id
    reservation.decided_at = now
    return reservation_views(db, [save(db, reservation)])[0]
