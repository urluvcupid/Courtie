from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field, validator


class VenueRead(BaseModel):
    id: int
    name: str
    sport_type: str
    description: str
    address: str
    latitude: float
    longitude: float
    condition: str
    current_player_count: int
    joining_count: int


class VenueCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    sport_type: str = Field(..., min_length=1, max_length=50)
    description: str = Field(..., min_length=1, max_length=500)
    address: str = Field(..., min_length=1, max_length=200)
    latitude: float
    longitude: float
    condition: str = Field(..., min_length=1, max_length=50)


class VenueUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=120)
    sport_type: Optional[str] = Field(default=None, min_length=1, max_length=50)
    description: Optional[str] = Field(default=None, min_length=1, max_length=500)
    address: Optional[str] = Field(default=None, min_length=1, max_length=200)
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    condition: Optional[str] = Field(default=None, min_length=1, max_length=50)


class VenueAdminResponse(BaseModel):
    message: str
    venue: VenueRead


class DeleteVenueResponse(BaseModel):
    message: str
    venue_id: int


class UserRegister(BaseModel):
    username: str = Field(..., min_length=1, max_length=50)
    password: str = Field(..., min_length=6, max_length=128)
    display_name: str = Field(..., min_length=1, max_length=80)
    age_group: Literal["under_18", "18_plus"]
    default_skill: Literal["beginner", "intermediate", "advanced"]
    favorite_sport: Optional[str] = Field(default=None, max_length=50)


class UserLogin(BaseModel):
    username: str = Field(..., min_length=1, max_length=50)
    password: str = Field(..., min_length=1, max_length=128)


class UserRead(BaseModel):
    id: int
    username: str
    display_name: str
    age_group: Literal["under_18", "18_plus"]
    default_skill: Literal["beginner", "intermediate", "advanced"]
    favorite_sport: Optional[str] = None
    role: Literal["user", "admin"]
    created_at: datetime

    class Config:
        orm_mode = True
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserRead


class UserUpdate(BaseModel):
    display_name: Optional[str] = Field(default=None, min_length=1, max_length=80)
    age_group: Optional[Literal["under_18", "18_plus"]] = None
    default_skill: Optional[Literal["beginner", "intermediate", "advanced"]] = None
    favorite_sport: Optional[str] = Field(default=None, max_length=50)


class PlayerStatusCreate(BaseModel):
    username: str = Field(..., min_length=1, max_length=50)
    status: Literal["playing", "joining"]
    skill: Literal["beginner", "intermediate", "advanced"]
    age_group: Literal["under_18", "18_plus"]


class PlayerStatusMeCreate(BaseModel):
    status: Literal["playing", "joining"]
    skill: Literal["beginner", "intermediate", "advanced"]

    class Config:
        extra = "forbid"


class PlayerStatusRead(PlayerStatusCreate):
    id: int
    venue_id: int
    created_at: datetime

    class Config:
        orm_mode = True
        from_attributes = True


class VenuePlayerRead(PlayerStatusCreate):
    id: int
    created_at: datetime
    display_name: Optional[str] = None

    class Config:
        orm_mode = True
        from_attributes = True


class VenueDetailRead(VenueRead):
    players: list[VenuePlayerRead]


class PlayerStatusSummary(PlayerStatusCreate):
    id: int
    venue_id: int
    display_name: Optional[str] = None

    class Config:
        orm_mode = True
        from_attributes = True


class PlayerStatusResponse(BaseModel):
    message: str
    action: Literal["created", "updated"]
    player: PlayerStatusSummary
    current_player_count: int
    joining_count: int


class MessageCreate(BaseModel):
    username: str = Field(..., min_length=1, max_length=50)
    text: str = Field(..., min_length=1, max_length=500)


class MessageMeCreate(BaseModel):
    text: str = Field(..., min_length=1, max_length=500)

    class Config:
        extra = "forbid"


class MessageRead(MessageCreate):
    id: int
    venue_id: int
    created_at: datetime
    display_name: Optional[str] = None

    class Config:
        orm_mode = True
        from_attributes = True


class MessageSummary(MessageCreate):
    id: int
    venue_id: int
    display_name: Optional[str] = None

    class Config:
        orm_mode = True
        from_attributes = True


class MessageResponse(BaseModel):
    message: str
    created_message: MessageSummary


class UserMessageVenueRead(BaseModel):
    id: int
    name: str
    sport_type: str
    address: str


class UserMessageRead(BaseModel):
    id: int
    text: str
    created_at: datetime
    venue_id: int
    venue: UserMessageVenueRead


class UserMessagesResponse(BaseModel):
    messages: list[UserMessageRead]


class DeleteMessageResponse(BaseModel):
    message: str
    message_id: int


class ReportCreate(BaseModel):
    reason: Literal[
        "inappropriate_content",
        "harassment",
        "spam",
        "unsafe_behavior",
        "other",
    ]
    comment: Optional[str] = Field(default=None, max_length=500)

    class Config:
        extra = "forbid"


class ReportRead(BaseModel):
    id: int
    reporter_username: str
    message_id: int
    venue_id: int
    reason: str
    comment: Optional[str] = None
    status: Literal["open", "resolved"]
    created_at: datetime
    resolved_at: Optional[datetime] = None

    class Config:
        orm_mode = True
        from_attributes = True


class ReportResponse(BaseModel):
    message: str
    report: ReportRead


class AdminReportRead(BaseModel):
    id: int
    message_id: int
    venue_id: int
    reason: str
    comment: Optional[str] = None
    status: Literal["open", "resolved"]
    created_at: datetime
    resolved_at: Optional[datetime] = None
    reporter_username: str
    message_text: str
    message_author_username: str
    venue_name: str


class AdminReportsResponse(BaseModel):
    reports: list[AdminReportRead]


class ResolveReportResponse(BaseModel):
    message: str
    report: ReportRead


class AdminDeleteMessageResponse(BaseModel):
    message: str
    message_id: int


class GameCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=120)
    sport_type: Optional[str] = Field(default=None, min_length=1, max_length=50)
    description: Optional[str] = Field(default=None, max_length=500)
    scheduled_at: datetime
    max_players: int = Field(..., ge=1, le=100)
    required_skill: Literal["beginner", "intermediate", "advanced", "any"]

    class Config:
        extra = "forbid"


class GameUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=120)
    description: Optional[str] = Field(default=None, max_length=500)
    scheduled_at: Optional[datetime] = None
    max_players: Optional[int] = Field(default=None, ge=1, le=100)
    required_skill: Optional[Literal["beginner", "intermediate", "advanced", "any"]] = None

    class Config:
        extra = "forbid"


class GameParticipantRead(BaseModel):
    id: int
    username: str
    display_name: Optional[str] = None
    joined_at: datetime

    class Config:
        orm_mode = True
        from_attributes = True


class GameVenueRead(BaseModel):
    id: int
    name: str
    sport_type: str
    address: str

    class Config:
        orm_mode = True
        from_attributes = True


class GameRead(BaseModel):
    id: int
    venue_id: int
    title: str
    sport_type: str
    description: Optional[str] = None
    scheduled_at: datetime
    max_players: int
    required_skill: Literal["beginner", "intermediate", "advanced", "any"]
    status: Literal["open", "cancelled", "completed"]
    created_by_username: str
    created_by_display_name: Optional[str] = None
    created_at: datetime
    participants_count: int
    participants: list[GameParticipantRead]

    class Config:
        orm_mode = True
        from_attributes = True


class GameDetailRead(GameRead):
    venue: GameVenueRead


class GameResponse(BaseModel):
    message: str
    game: GameRead


class GameDetailResponse(BaseModel):
    message: str
    game: GameDetailRead


class UserGamesResponse(BaseModel):
    games: list[GameDetailRead]


class DeleteGameResponse(BaseModel):
    message: str
    game_id: int


class PublicUserStats(BaseModel):
    created_games_count: int
    joined_games_count: int
    messages_count: int


class PublicUserProfileRead(BaseModel):
    username: str
    display_name: str
    age_group: Literal["under_18", "18_plus"]
    default_skill: Literal["beginner", "intermediate", "advanced"]
    favorite_sport: Optional[str] = None
    role: Literal["user", "admin"]
    created_at: datetime
    stats: PublicUserStats


class UserCreatedGamesResponse(BaseModel):
    games: list[GameDetailRead]


class AdoptionPredictionRequest(BaseModel):
    answers: list[int] = Field(..., min_length=4, max_length=4)

    @validator("answers")
    def answers_must_be_between_one_and_five(cls, answers):
        if any(answer < 1 or answer > 5 for answer in answers):
            raise ValueError("Each answer must be between 1 and 5.")
        return answers


class AdoptionPredictionRead(BaseModel):
    message: str
    prediction: str
    positive_signals: int
    required_signals: int


class LeavePlayerResponse(BaseModel):
    message: str
    username: str
    venue_id: int


class UserActivityRead(BaseModel):
    venue: VenueRead
    status: Literal["playing", "joining"]
    skill: Literal["beginner", "intermediate", "advanced"]
    age_group: Literal["under_18", "18_plus"]
    joined_at: datetime


class UserActivityResponse(BaseModel):
    current_activity: Optional[UserActivityRead] = None
