from datetime import datetime
from enum import Enum
from uuid import UUID, uuid4

from sqlalchemy import DateTime, Enum as SqlEnum, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from database import Baza


class StatusZavdannia(Enum):
    TODO = "ToDo"
    IN_PROGRESS = "InProgress"
    DONE = "Done"


class ZavdanniaModel(Baza):
    __tablename__ = "zavdannia"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    description: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.now)
    schedule_for: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    status: Mapped[StatusZavdannia] = mapped_column(
        SqlEnum(StatusZavdannia, name="status_zavdannia"),
        nullable=False,
        default=StatusZavdannia.TODO,
    )