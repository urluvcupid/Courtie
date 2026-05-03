import os
from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException, Response, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy import and_, or_
from sqlalchemy.orm import Session

from .database import Base, engine, get_db
from . import models, schemas


app = FastAPI(title="Courtie API")
pwd_context = CryptContext(schemes=["bcrypt_sha256"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")

SECRET_KEY = os.getenv("COURTIE_SECRET_KEY", "courtie-development-secret-key")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24
GAME_SCHEDULE_WINDOW_DAYS = 14


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + (
        expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def get_user_by_username(db: Session, username: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.username == username).first()


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> models.User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = get_user_by_username(db, username=username)
    if user is None:
        raise credentials_exception
    return user


def require_admin(current_user: models.User = Depends(get_current_user)) -> models.User:
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access is required.",
        )
    return current_user


def get_venue_or_404(db: Session, venue_id: int) -> models.Venue:
    venue = db.query(models.Venue).filter(models.Venue.id == venue_id).first()
    if venue is None:
        raise HTTPException(status_code=404, detail="Venue not found")
    return venue


def get_game_or_404(db: Session, game_id: int) -> models.Game:
    game = db.query(models.Game).filter(models.Game.id == game_id).first()
    if game is None:
        raise HTTPException(status_code=404, detail="Game not found")
    return game


def normalize_datetime(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value
    return value.astimezone(timezone.utc).replace(tzinfo=None)


def validate_game_scheduled_at(value: datetime) -> datetime:
    scheduled_at = normalize_datetime(value)
    current_time = datetime.utcnow()
    latest_allowed = current_time + timedelta(days=GAME_SCHEDULE_WINDOW_DAYS)
    if scheduled_at < current_time or scheduled_at > latest_allowed:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Games can only be scheduled within the next 14 days.",
        )
    return scheduled_at


def is_game_expired(game: models.Game, now: Optional[datetime] = None) -> bool:
    current_time = now or datetime.utcnow()
    return game.scheduled_at + timedelta(hours=24) < current_time


def relevant_game_filter(now: Optional[datetime] = None):
    current_time = now or datetime.utcnow()
    recent_cutoff = current_time - timedelta(hours=24)
    return or_(
        and_(
            models.Game.status == "open",
            models.Game.scheduled_at >= current_time,
        ),
        and_(
            models.Game.status.in_(["cancelled", "completed"]),
            models.Game.scheduled_at >= recent_cutoff,
        ),
    )


def game_ordering(now: Optional[datetime] = None):
    return (
        models.Game.scheduled_at.asc(),
        models.Game.created_at.desc(),
    )


def active_created_game_filter(username: str, now: Optional[datetime] = None):
    current_time = now or datetime.utcnow()
    active_cutoff = current_time - timedelta(hours=24)
    return and_(
        models.Game.created_by_username == username,
        models.Game.status == "open",
        models.Game.scheduled_at >= active_cutoff,
    )


def participant_count(db: Session, game_id: int) -> int:
    return (
        db.query(models.GameParticipant)
        .filter(models.GameParticipant.game_id == game_id)
        .count()
    )


def ensure_can_manage_game(game: models.Game, current_user: models.User):
    if (
        game.created_by_username != current_user.username
        and current_user.role != "admin"
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the game creator or an admin can manage this game.",
        )


def display_name_map(db: Session, usernames: list[str]) -> dict:
    unique_usernames = sorted({username for username in usernames if username})
    if not unique_usernames:
        return {}

    users = db.query(models.User).filter(models.User.username.in_(unique_usernames)).all()
    return {user.username: user.display_name for user in users}


def display_name_for(db: Session, username: str) -> str:
    return display_name_map(db, [username]).get(username, username)


def venue_player_counts(db: Session, venue_id: int) -> dict:
    current_player_count = (
        db.query(models.PlayerStatus)
        .filter(
            models.PlayerStatus.venue_id == venue_id,
            models.PlayerStatus.status == "playing",
        )
        .count()
    )
    joining_count = (
        db.query(models.PlayerStatus)
        .filter(
            models.PlayerStatus.venue_id == venue_id,
            models.PlayerStatus.status == "joining",
        )
        .count()
    )
    return {
        "current_player_count": current_player_count,
        "joining_count": joining_count,
    }


def venue_response(db: Session, venue: models.Venue) -> dict:
    counts = venue_player_counts(db, venue.id)

    return {
        "id": venue.id,
        "name": venue.name,
        "sport_type": venue.sport_type,
        "description": venue.description,
        "address": venue.address,
        "latitude": venue.latitude,
        "longitude": venue.longitude,
        "condition": venue.condition,
        **counts,
    }


def player_status_response(
    db: Session,
    player_status: models.PlayerStatus,
    display_names: Optional[dict] = None,
) -> dict:
    names = display_names or display_name_map(db, [player_status.username])
    return {
        "id": player_status.id,
        "username": player_status.username,
        "display_name": names.get(player_status.username, player_status.username),
        "status": player_status.status,
        "skill": player_status.skill,
        "age_group": player_status.age_group,
        "venue_id": player_status.venue_id,
        "created_at": player_status.created_at,
    }


def message_response(
    db: Session,
    message: models.Message,
    display_names: Optional[dict] = None,
) -> dict:
    names = display_names or display_name_map(db, [message.username])
    return {
        "id": message.id,
        "username": message.username,
        "display_name": names.get(message.username, message.username),
        "text": message.text,
        "venue_id": message.venue_id,
        "created_at": message.created_at,
    }


def admin_report_response(report: models.Report) -> dict:
    message = report.message
    venue = report.venue

    return {
        "id": report.id,
        "message_id": report.message_id,
        "venue_id": report.venue_id,
        "reason": report.reason,
        "comment": report.comment,
        "status": report.status,
        "created_at": report.created_at,
        "resolved_at": report.resolved_at,
        "reporter_username": report.reporter_username,
        "message_text": message.text if message is not None else "",
        "message_author_username": message.username if message is not None else "",
        "venue_name": venue.name if venue is not None else "Unknown venue",
    }


def game_response(db: Session, game: models.Game, include_venue: bool = False) -> dict:
    participants = (
        db.query(models.GameParticipant)
        .filter(models.GameParticipant.game_id == game.id)
        .order_by(models.GameParticipant.joined_at)
        .all()
    )
    names = display_name_map(
        db,
        [game.created_by_username]
        + [participant.username for participant in participants],
    )
    response = {
        "id": game.id,
        "venue_id": game.venue_id,
        "title": game.title,
        "sport_type": game.sport_type,
        "description": game.description,
        "scheduled_at": game.scheduled_at,
        "max_players": game.max_players,
        "required_skill": game.required_skill,
        "status": game.status,
        "created_by_username": game.created_by_username,
        "created_by_display_name": names.get(
            game.created_by_username,
            game.created_by_username,
        ),
        "created_at": game.created_at,
        "participants_count": len(participants),
        "participants": [
            {
                "id": participant.id,
                "username": participant.username,
                "display_name": names.get(participant.username, participant.username),
                "joined_at": participant.joined_at,
            }
            for participant in participants
        ],
    }

    if include_venue and game.venue is not None:
        response["venue"] = {
            "id": game.venue.id,
            "name": game.venue.name,
            "sport_type": game.venue.sport_type,
            "address": game.venue.address,
        }

    return response


def upsert_player_status(
    db: Session,
    venue_id: int,
    username: str,
    status_value: str,
    skill: str,
    age_group: str,
) -> tuple[models.PlayerStatus, str, str]:
    status_record = (
        db.query(models.PlayerStatus)
        .filter(
            models.PlayerStatus.username == username,
            models.PlayerStatus.venue_id == venue_id,
        )
        .first()
    )

    if status_record is None:
        active_elsewhere = (
            db.query(models.PlayerStatus)
            .filter(
                models.PlayerStatus.username == username,
                models.PlayerStatus.venue_id != venue_id,
            )
            .first()
        )
        if active_elsewhere is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=(
                    "This user is already active at another venue. "
                    "Leave the current venue before joining a new one."
                ),
            )

        status_record = models.PlayerStatus(
            username=username,
            venue_id=venue_id,
        )
        db.add(status_record)
        action = "created"
        message = "User joined venue successfully."
    else:
        action = "updated"
        message = "Existing user status updated for this venue."

    status_record.status = status_value
    status_record.skill = skill
    status_record.age_group = age_group
    return status_record, action, message


@app.get("/")
def root():
    return {"message": "Courtie backend is running"}


@app.post(
    "/auth/register",
    response_model=schemas.UserRead,
    status_code=status.HTTP_201_CREATED,
)
def register_user(user_data: schemas.UserRegister, db: Session = Depends(get_db)):
    existing_user = get_user_by_username(db, user_data.username)
    if existing_user is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username is already registered.",
        )

    user = models.User(
        username=user_data.username,
        hashed_password=get_password_hash(user_data.password),
        display_name=user_data.display_name,
        age_group=user_data.age_group,
        default_skill=user_data.default_skill,
        favorite_sport=user_data.favorite_sport,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@app.post("/auth/login", response_model=schemas.TokenResponse)
def login_user(credentials: schemas.UserLogin, db: Session = Depends(get_db)):
    user = get_user_by_username(db, credentials.username)
    if user is None or not verify_password(
        credentials.password,
        user.hashed_password,
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(data={"sub": user.username})
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user,
    }


@app.post("/auth/token")
def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    user = get_user_by_username(db, form_data.username)
    if user is None or not verify_password(
        form_data.password,
        user.hashed_password,
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(data={"sub": user.username})
    return {
        "access_token": access_token,
        "token_type": "bearer",
    }


@app.get("/auth/me", response_model=schemas.UserRead)
def auth_me(current_user: models.User = Depends(get_current_user)):
    return current_user


@app.get("/users/me", response_model=schemas.UserRead)
def get_profile(current_user: models.User = Depends(get_current_user)):
    return current_user


@app.patch("/users/me", response_model=schemas.UserRead)
def update_profile(
    profile_data: schemas.UserUpdate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if hasattr(profile_data, "model_dump"):
        update_data = profile_data.model_dump(exclude_unset=True)
    else:
        update_data = profile_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(current_user, field, value)

    db.commit()
    db.refresh(current_user)
    return current_user


@app.get("/users/me/activity", response_model=schemas.UserActivityResponse)
def get_my_activity(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    status_record = (
        db.query(models.PlayerStatus)
        .filter(
            models.PlayerStatus.username == current_user.username,
            models.PlayerStatus.status.in_(["playing", "joining"]),
        )
        .order_by(models.PlayerStatus.created_at.desc())
        .first()
    )

    if status_record is None or status_record.venue is None:
        return {"current_activity": None}

    return {
        "current_activity": {
            "venue": venue_response(db, status_record.venue),
            "status": status_record.status,
            "skill": status_record.skill,
            "age_group": status_record.age_group,
            "joined_at": status_record.created_at,
        }
    }


@app.get("/users/me/games", response_model=schemas.UserGamesResponse)
def get_my_games(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    participations = (
        db.query(models.GameParticipant)
        .join(models.Game)
        .filter(
            models.GameParticipant.username == current_user.username,
            relevant_game_filter(),
        )
        .order_by(*game_ordering())
        .all()
    )

    return {
        "games": [
            game_response(db, participation.game, include_venue=True)
            for participation in participations
            if participation.game is not None
        ]
    }


@app.get(
    "/users/me/created-games",
    response_model=schemas.UserCreatedGamesResponse,
)
def get_my_created_games(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    games = (
        db.query(models.Game)
        .filter(
            models.Game.created_by_username == current_user.username,
            relevant_game_filter(),
        )
        .order_by(*game_ordering())
        .all()
    )

    return {
        "games": [
            game_response(db, game, include_venue=True)
            for game in games
        ]
    }


@app.get("/users/me/messages", response_model=schemas.UserMessagesResponse)
def get_my_messages(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    messages = (
        db.query(models.Message)
        .filter(models.Message.username == current_user.username)
        .order_by(models.Message.created_at.desc())
        .all()
    )

    return {
        "messages": [
            {
                "id": message.id,
                "text": message.text,
                "created_at": message.created_at,
                "venue_id": message.venue_id,
                "venue": {
                    "id": message.venue.id,
                    "name": message.venue.name,
                    "sport_type": message.venue.sport_type,
                    "address": message.venue.address,
                },
            }
            for message in messages
            if message.venue is not None
        ]
    }


@app.get("/users/{username}/public", response_model=schemas.PublicUserProfileRead)
def get_public_user_profile(username: str, db: Session = Depends(get_db)):
    user = get_user_by_username(db, username=username)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    return {
        "username": user.username,
        "display_name": user.display_name,
        "age_group": user.age_group,
        "default_skill": user.default_skill,
        "favorite_sport": user.favorite_sport,
        "role": user.role,
        "created_at": user.created_at,
        "stats": {
            "created_games_count": (
                db.query(models.Game)
                .filter(models.Game.created_by_username == user.username)
                .count()
            ),
            "joined_games_count": (
                db.query(models.GameParticipant)
                .filter(models.GameParticipant.username == user.username)
                .count()
            ),
            "messages_count": (
                db.query(models.Message)
                .filter(models.Message.username == user.username)
                .count()
            ),
        },
    }


@app.delete(
    "/users/me/messages/{message_id}",
    response_model=schemas.DeleteMessageResponse,
)
def delete_my_message(
    message_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    message_record = (
        db.query(models.Message).filter(models.Message.id == message_id).first()
    )
    if message_record is None:
        raise HTTPException(status_code=404, detail="Message not found")
    if message_record.username != current_user.username:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can delete only your own messages.",
        )

    db.delete(message_record)
    db.commit()
    return {
        "message": "Message deleted successfully.",
        "message_id": message_id,
    }


@app.post(
    "/admin/venues",
    response_model=schemas.VenueAdminResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_admin_venue(
    venue_data: schemas.VenueCreate,
    admin_user: models.User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    venue = models.Venue(
        name=venue_data.name,
        sport_type=venue_data.sport_type,
        description=venue_data.description,
        address=venue_data.address,
        latitude=venue_data.latitude,
        longitude=venue_data.longitude,
        condition=venue_data.condition,
    )
    db.add(venue)
    db.commit()
    db.refresh(venue)
    return {
        "message": "Venue created successfully.",
        "venue": venue_response(db, venue),
    }


@app.patch("/admin/venues/{venue_id}", response_model=schemas.VenueAdminResponse)
def update_admin_venue(
    venue_id: int,
    venue_data: schemas.VenueUpdate,
    admin_user: models.User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    venue = get_venue_or_404(db, venue_id)
    if hasattr(venue_data, "model_dump"):
        update_data = venue_data.model_dump(exclude_unset=True)
    else:
        update_data = venue_data.dict(exclude_unset=True)

    for field, value in update_data.items():
        setattr(venue, field, value)

    db.commit()
    db.refresh(venue)
    return {
        "message": "Venue updated successfully.",
        "venue": venue_response(db, venue),
    }


@app.delete("/admin/venues/{venue_id}", response_model=schemas.DeleteVenueResponse)
def delete_admin_venue(
    venue_id: int,
    admin_user: models.User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    venue = get_venue_or_404(db, venue_id)
    db.delete(venue)
    db.commit()
    return {
        "message": "Venue deleted successfully.",
        "venue_id": venue_id,
    }


@app.get("/admin/reports", response_model=schemas.AdminReportsResponse)
def list_admin_reports(
    admin_user: models.User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    reports = (
        db.query(models.Report)
        .filter(models.Report.status == "open")
        .order_by(models.Report.created_at.desc())
        .all()
    )
    return {
        "reports": [admin_report_response(report) for report in reports],
    }


@app.patch(
    "/admin/reports/{report_id}/resolve",
    response_model=schemas.ResolveReportResponse,
)
def resolve_admin_report(
    report_id: int,
    admin_user: models.User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    report = db.query(models.Report).filter(models.Report.id == report_id).first()
    if report is None:
        raise HTTPException(status_code=404, detail="Report not found")

    report.status = "resolved"
    report.resolved_at = datetime.utcnow()
    db.commit()
    db.refresh(report)
    return {
        "message": "Report resolved successfully.",
        "report": report,
    }


@app.delete(
    "/admin/messages/{message_id}",
    response_model=schemas.AdminDeleteMessageResponse,
)
def delete_admin_message(
    message_id: int,
    admin_user: models.User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    message_record = (
        db.query(models.Message).filter(models.Message.id == message_id).first()
    )
    if message_record is None:
        raise HTTPException(status_code=404, detail="Message not found")

    db.delete(message_record)
    db.commit()
    return {
        "message": "Message deleted successfully.",
        "message_id": message_id,
    }


@app.get("/venues", response_model=list[schemas.VenueRead])
def list_venues(db: Session = Depends(get_db)):
    venues = db.query(models.Venue).order_by(models.Venue.name).all()
    return [venue_response(db, venue) for venue in venues]


@app.get("/venues/{venue_id}", response_model=schemas.VenueDetailRead)
def get_venue(venue_id: int, db: Session = Depends(get_db)):
    venue = get_venue_or_404(db, venue_id)
    players = (
        db.query(models.PlayerStatus)
        .filter(models.PlayerStatus.venue_id == venue_id)
        .order_by(models.PlayerStatus.created_at)
        .all()
    )
    names = display_name_map(db, [player.username for player in players])
    return {
        **venue_response(db, venue),
        "players": [player_status_response(db, player, names) for player in players],
    }


@app.post(
    "/venues/{venue_id}/games",
    response_model=schemas.GameResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_game(
    venue_id: int,
    game_data: schemas.GameCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    venue = get_venue_or_404(db, venue_id)
    scheduled_at = validate_game_scheduled_at(game_data.scheduled_at)

    if current_user.role != "admin":
        active_created_game = (
            db.query(models.Game)
            .filter(active_created_game_filter(current_user.username))
            .first()
        )
        if active_created_game is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=(
                    "You already have an active created event. "
                    "Edit, cancel, or delete it before creating another one."
                ),
            )

    description = None
    if game_data.description and game_data.description.strip():
        description = game_data.description.strip()

    game = models.Game(
        venue_id=venue_id,
        title=game_data.title.strip(),
        sport_type=venue.sport_type,
        description=description,
        scheduled_at=scheduled_at,
        max_players=game_data.max_players,
        required_skill=game_data.required_skill,
        status="open",
        created_by_username=current_user.username,
    )
    db.add(game)
    db.flush()
    db.add(
        models.GameParticipant(
            game_id=game.id,
            username=current_user.username,
        )
    )
    db.commit()
    db.refresh(game)
    return {
        "message": "Game created successfully.",
        "game": game_response(db, game),
    }


@app.get("/venues/{venue_id}/games", response_model=list[schemas.GameRead])
def list_venue_games(venue_id: int, db: Session = Depends(get_db)):
    get_venue_or_404(db, venue_id)
    games = (
        db.query(models.Game)
        .filter(
            models.Game.venue_id == venue_id,
            relevant_game_filter(),
        )
        .order_by(*game_ordering())
        .all()
    )
    return [game_response(db, game) for game in games]


@app.post(
    "/venues/{venue_id}/join",
    response_model=schemas.PlayerStatusResponse,
    status_code=status.HTTP_201_CREATED,
)
def join_venue(
    venue_id: int,
    player_status: schemas.PlayerStatusCreate,
    response: Response,
    db: Session = Depends(get_db),
):
    get_venue_or_404(db, venue_id)

    status_record, action, message = upsert_player_status(
        db=db,
        venue_id=venue_id,
        username=player_status.username,
        status_value=player_status.status,
        skill=player_status.skill,
        age_group=player_status.age_group,
    )
    if action == "updated":
        response.status_code = status.HTTP_200_OK

    db.commit()
    db.refresh(status_record)
    counts = venue_player_counts(db, venue_id)
    return {
        "message": message,
        "action": action,
        "player": player_status_response(db, status_record),
        **counts,
    }


@app.post(
    "/venues/{venue_id}/join/me",
    response_model=schemas.PlayerStatusResponse,
    status_code=status.HTTP_201_CREATED,
)
def join_venue_as_me(
    venue_id: int,
    player_status: schemas.PlayerStatusMeCreate,
    response: Response,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    get_venue_or_404(db, venue_id)
    status_record, action, message = upsert_player_status(
        db=db,
        venue_id=venue_id,
        username=current_user.username,
        status_value=player_status.status,
        skill=player_status.skill,
        age_group=current_user.age_group,
    )
    if action == "updated":
        response.status_code = status.HTTP_200_OK

    db.commit()
    db.refresh(status_record)
    counts = venue_player_counts(db, venue_id)
    return {
        "message": message,
        "action": action,
        "player": player_status_response(db, status_record),
        **counts,
    }


@app.delete(
    "/venues/{venue_id}/players/{username}",
    response_model=schemas.LeavePlayerResponse,
)
def leave_venue(venue_id: int, username: str, db: Session = Depends(get_db)):
    get_venue_or_404(db, venue_id)
    status_record = (
        db.query(models.PlayerStatus)
        .filter(
            models.PlayerStatus.username == username,
            models.PlayerStatus.venue_id == venue_id,
        )
        .first()
    )
    if status_record is None:
        raise HTTPException(status_code=404, detail="Player status not found")

    db.delete(status_record)
    db.commit()
    return {
        "message": "User left the venue successfully.",
        "username": username,
        "venue_id": venue_id,
    }


@app.delete(
    "/venues/{venue_id}/leave/me",
    response_model=schemas.LeavePlayerResponse,
)
def leave_venue_as_me(
    venue_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    get_venue_or_404(db, venue_id)
    status_record = (
        db.query(models.PlayerStatus)
        .filter(
            models.PlayerStatus.username == current_user.username,
            models.PlayerStatus.venue_id == venue_id,
        )
        .first()
    )
    if status_record is None:
        raise HTTPException(status_code=404, detail="Player status not found")

    db.delete(status_record)
    db.commit()
    return {
        "message": "User left the venue successfully.",
        "username": current_user.username,
        "venue_id": venue_id,
    }


@app.get("/venues/{venue_id}/messages", response_model=list[schemas.MessageRead])
def list_messages(venue_id: int, db: Session = Depends(get_db)):
    get_venue_or_404(db, venue_id)
    messages = (
        db.query(models.Message)
        .filter(models.Message.venue_id == venue_id)
        .order_by(models.Message.created_at)
        .all()
    )
    names = display_name_map(db, [message.username for message in messages])
    return [message_response(db, message, names) for message in messages]


@app.post(
    "/venues/{venue_id}/messages",
    response_model=schemas.MessageResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_message(
    venue_id: int,
    message: schemas.MessageCreate,
    db: Session = Depends(get_db),
):
    get_venue_or_404(db, venue_id)

    message_record = models.Message(
        username=message.username,
        text=message.text,
        venue_id=venue_id,
    )
    db.add(message_record)
    db.commit()
    db.refresh(message_record)
    return {
        "message": "Message created successfully.",
        "created_message": message_response(db, message_record),
    }


@app.post(
    "/venues/{venue_id}/messages/me",
    response_model=schemas.MessageResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_message_as_me(
    venue_id: int,
    message: schemas.MessageMeCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    get_venue_or_404(db, venue_id)

    message_record = models.Message(
        username=current_user.username,
        text=message.text,
        venue_id=venue_id,
    )
    db.add(message_record)
    db.commit()
    db.refresh(message_record)
    return {
        "message": "Message created successfully.",
        "created_message": message_response(db, message_record),
    }


@app.delete(
    "/venues/{venue_id}/messages/{message_id}/me",
    response_model=schemas.DeleteMessageResponse,
)
def delete_venue_message_as_me(
    venue_id: int,
    message_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    get_venue_or_404(db, venue_id)
    message_record = (
        db.query(models.Message)
        .filter(
            models.Message.id == message_id,
            models.Message.venue_id == venue_id,
        )
        .first()
    )
    if message_record is None:
        raise HTTPException(status_code=404, detail="Message not found")
    if message_record.username != current_user.username:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can delete only your own messages.",
        )

    db.delete(message_record)
    db.commit()
    return {
        "message": "Message deleted successfully.",
        "message_id": message_id,
    }


@app.post(
    "/messages/{message_id}/report",
    response_model=schemas.ReportResponse,
    status_code=status.HTTP_201_CREATED,
)
def report_message(
    message_id: int,
    report_data: schemas.ReportCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    message_record = (
        db.query(models.Message).filter(models.Message.id == message_id).first()
    )
    if message_record is None:
        raise HTTPException(status_code=404, detail="Message not found")

    if message_record.username == current_user.username:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot report your own message.",
        )

    existing_open_report = (
        db.query(models.Report)
        .filter(
            models.Report.reporter_username == current_user.username,
            models.Report.message_id == message_id,
            models.Report.status == "open",
        )
        .first()
    )
    if existing_open_report is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You already have an open report for this message.",
        )

    comment = None
    if report_data.comment and report_data.comment.strip():
        comment = report_data.comment.strip()

    report = models.Report(
        reporter_username=current_user.username,
        message_id=message_record.id,
        venue_id=message_record.venue_id,
        reason=report_data.reason,
        comment=comment,
        status="open",
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return {
        "message": "Report submitted successfully.",
        "report": report,
    }


@app.get("/games/{game_id}", response_model=schemas.GameDetailRead)
def get_game(game_id: int, db: Session = Depends(get_db)):
    game = get_game_or_404(db, game_id)
    return game_response(db, game, include_venue=True)


@app.patch("/games/{game_id}", response_model=schemas.GameResponse)
def update_game(
    game_id: int,
    game_data: schemas.GameUpdate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    game = get_game_or_404(db, game_id)
    ensure_can_manage_game(game, current_user)

    if game.status in ["cancelled", "completed"] or is_game_expired(game):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cancelled, completed, or expired games cannot be updated.",
        )

    if hasattr(game_data, "model_dump"):
        update_data = game_data.model_dump(exclude_unset=True)
    else:
        update_data = game_data.dict(exclude_unset=True)

    if "title" in update_data:
        if update_data["title"] is None:
            raise HTTPException(status_code=400, detail="Title is required.")
        game.title = update_data["title"].strip()

    if "description" in update_data:
        description = update_data["description"]
        game.description = description.strip() if description and description.strip() else None

    if "scheduled_at" in update_data:
        if update_data["scheduled_at"] is None:
            raise HTTPException(
                status_code=400,
                detail="Scheduled time is required.",
            )
        game.scheduled_at = validate_game_scheduled_at(update_data["scheduled_at"])

    if "max_players" in update_data:
        if update_data["max_players"] is None:
            raise HTTPException(
                status_code=400,
                detail="Max players is required.",
            )
        current_participant_count = participant_count(db, game_id)
        if update_data["max_players"] < current_participant_count:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Max players cannot be lower than current participant count.",
            )
        game.max_players = update_data["max_players"]

    if "required_skill" in update_data:
        if update_data["required_skill"] is None:
            raise HTTPException(
                status_code=400,
                detail="Required skill is required.",
            )
        game.required_skill = update_data["required_skill"]

    db.commit()
    db.refresh(game)
    return {
        "message": "Game updated successfully.",
        "game": game_response(db, game),
    }


@app.delete("/games/{game_id}", response_model=schemas.DeleteGameResponse)
def delete_game(
    game_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    game = get_game_or_404(db, game_id)
    ensure_can_manage_game(game, current_user)
    db.delete(game)
    db.commit()
    return {
        "message": "Game deleted successfully.",
        "game_id": game_id,
    }


@app.delete("/admin/games/{game_id}", response_model=schemas.DeleteGameResponse)
def delete_admin_game(
    game_id: int,
    admin_user: models.User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    game = get_game_or_404(db, game_id)
    db.delete(game)
    db.commit()
    return {
        "message": "Game deleted successfully.",
        "game_id": game_id,
    }


@app.post("/games/{game_id}/join", response_model=schemas.GameResponse)
def join_game(
    game_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    game = get_game_or_404(db, game_id)
    if game.status != "open":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This game is not open for joining.",
        )

    existing_participant = (
        db.query(models.GameParticipant)
        .filter(
            models.GameParticipant.game_id == game_id,
            models.GameParticipant.username == current_user.username,
        )
        .first()
    )
    if existing_participant is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You have already joined this game.",
        )

    participants_count = (
        db.query(models.GameParticipant)
        .filter(models.GameParticipant.game_id == game_id)
        .count()
    )
    if participants_count >= game.max_players:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This game is already full.",
        )

    db.add(
        models.GameParticipant(
            game_id=game_id,
            username=current_user.username,
        )
    )
    db.commit()
    db.refresh(game)
    return {
        "message": "Joined game successfully.",
        "game": game_response(db, game),
    }


@app.delete("/games/{game_id}/leave", response_model=schemas.GameResponse)
def leave_game(
    game_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    game = get_game_or_404(db, game_id)
    participant = (
        db.query(models.GameParticipant)
        .filter(
            models.GameParticipant.game_id == game_id,
            models.GameParticipant.username == current_user.username,
        )
        .first()
    )
    if participant is None:
        raise HTTPException(status_code=404, detail="Game participation not found")

    db.delete(participant)
    db.commit()
    db.refresh(game)
    return {
        "message": "Left game successfully.",
        "game": game_response(db, game),
    }


@app.patch("/games/{game_id}/cancel", response_model=schemas.GameResponse)
def cancel_game(
    game_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    game = get_game_or_404(db, game_id)
    if (
        game.created_by_username != current_user.username
        and current_user.role != "admin"
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the game creator or an admin can cancel this game.",
        )

    if game.status == "completed":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Completed games cannot be cancelled.",
        )

    game.status = "cancelled"
    db.commit()
    db.refresh(game)
    return {
        "message": "Game cancelled successfully.",
        "game": game_response(db, game),
    }


@app.post("/predict-adoption", response_model=schemas.AdoptionPredictionRead)
def predict_adoption(payload: schemas.AdoptionPredictionRequest):
    high_answers = sum(1 for answer in payload.answers if answer >= 4)
    required_signals = 3

    return {
        "message": "Prediction calculated successfully.",
        "prediction": (
            "Likely to use Courtie"
            if high_answers >= required_signals
            else "Not likely to use Courtie"
        ),
        "positive_signals": high_answers,
        "required_signals": required_signals,
    }
