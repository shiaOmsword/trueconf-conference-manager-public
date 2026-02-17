from sqlalchemy import String, Text, Integer, Boolean, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .db import Base


class GroupDB(Base):
    __tablename__ = "groups"

    id: Mapped[str] = mapped_column(String(128), primary_key=True)  # group_id
    display_name: Mapped[str] = mapped_column(String(255), nullable=False)

    rights: Mapped[list[str]] = mapped_column(JSONB, nullable=False, default=list)
    call_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    allowed_webtools: Mapped[list[str]] = mapped_column(JSONB, nullable=False, default=list)

    # можно хранить сырой объект/диагностику, если хочешь:
    raw: Mapped[dict | None] = mapped_column(JSONB, nullable=True)

    description: Mapped[str | None] = mapped_column(Text, nullable=True)

class UserDB(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(128), primary_key=True)

    uid: Mapped[str | None] = mapped_column(String(255), nullable=True)
    avatar: Mapped[str | None] = mapped_column(Text, nullable=True)

    login_name: Mapped[str] = mapped_column(String(32), nullable=False)
    email: Mapped[str] = mapped_column(String(250), nullable=False)
    display_name: Mapped[str] = mapped_column(String(64), nullable=False)

    first_name: Mapped[str] = mapped_column(String(64), nullable=False, default="")
    last_name: Mapped[str] = mapped_column(String(64), nullable=False, default="")
    middle_name: Mapped[str] = mapped_column(String(64), nullable=False, default="")

    company: Mapped[str] = mapped_column(String(64), nullable=False, default="")
    branch: Mapped[str] = mapped_column(String(64), nullable=False, default="")
    address: Mapped[str] = mapped_column(String(128), nullable=False, default="")
    department: Mapped[str] = mapped_column(String(64), nullable=False, default="")
    job_title: Mapped[str] = mapped_column(String(64), nullable=False, default="")
    manager: Mapped[str] = mapped_column(String(64), nullable=False, default="")

    groups: Mapped[list[dict]] = mapped_column(JSONB, nullable=False, default=list)

    mobile_phone: Mapped[str] = mapped_column(String(50), nullable=False, default="")
    work_phone: Mapped[str] = mapped_column(String(50), nullable=False, default="")
    home_phone: Mapped[str] = mapped_column(String(50), nullable=False, default="")

    is_active: Mapped[int] = mapped_column(nullable=False, default=1)
    status: Mapped[int] = mapped_column(nullable=False, default=0)

    raw: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    
    
class ConferenceDB(Base):
    __tablename__ = "conferences"

    # TrueConf conference id (может быть авто-сгенерен TrueConf'ом)
    id: Mapped[str] = mapped_column(String(128), primary_key=True)

    owner: Mapped[str] = mapped_column(String(64), nullable=False)   # user_id
    topic: Mapped[str] = mapped_column(String(240), nullable=False)
    type: Mapped[int] = mapped_column(Integer, nullable=False)       # 0/1/3

    # полезно хранить состояние TrueConf (running/stopped) если отдаёт
    state: Mapped[str | None] = mapped_column(String(16), nullable=True)

    # created_at (unix ts) если TrueConf возвращает
    created_at: Mapped[int | None] = mapped_column(Integer, nullable=True)

    # можно хранить ссылку на страницу/виджет, если TrueConf вернул (на UI удобно)
    url: Mapped[str | None] = mapped_column(Text, nullable=True)
    webclient_url: Mapped[str | None] = mapped_column(Text, nullable=True)

    # теги, права, любые расширения — проще JSONB, чем плодить поля до стабилизации требований
    tags: Mapped[list[str]] = mapped_column(JSONB, nullable=False, default=list)
    rights: Mapped[dict | None] = mapped_column(JSONB, nullable=True)

    # сырой объект ответа TrueConf — очень помогает при дебаге несовпадений
    raw: Mapped[dict | None] = mapped_column(JSONB, nullable=True)

    invitations: Mapped[list["ConferenceInvitationDB"]] = relationship(
        back_populates="conference",
        cascade="all, delete-orphan",
        lazy="selectin",
    )    
    
class ConferenceInvitationDB(Base):
    __tablename__ = "conference_invitations"
    __table_args__ = (
        UniqueConstraint("conference_id", "user_id", name="uq_conf_invite_user"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    conference_id: Mapped[str] = mapped_column(
        String(128),
        ForeignKey("conferences.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Invitation.id (Identifier of user) — allowed 1..64 (в доке)
    user_id: Mapped[str] = mapped_column(String(64), nullable=False)

    # Invitation.display_name — allowed 1..64
    display_name: Mapped[str | None] = mapped_column(String(64), nullable=True)

    # Invitation.type: "user" | "custom" (guest)
    participant_type: Mapped[str | None] = mapped_column(String(16), nullable=True)

    # Invitation.is_owner (в ответах)
    is_owner: Mapped[bool | None] = mapped_column(Boolean, nullable=True)

    # Invitation.translator (nullable object)
    translator: Mapped[dict | None] = mapped_column(JSONB, nullable=True)

    # Вся “ObjectUser-часть” (uid, email, groups, phones, etc.)
    raw_user: Mapped[dict | None] = mapped_column(JSONB, nullable=True)

    # Любые дополнительные данные/ошибки/ответы по синку
    raw: Mapped[dict | None] = mapped_column(JSONB, nullable=True)

    conference: Mapped["ConferenceDB"] = relationship(back_populates="invitations")    