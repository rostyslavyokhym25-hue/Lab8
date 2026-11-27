from datetime import datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from models import StatusZavdannia, ZavdanniaModel


class RepozytoriiZavdan:
    def __init__(self, session: Session):
        self.session = session

    def stvoryty_zavdannia(self, description: str, schedule_for: datetime) -> ZavdanniaModel:
        novyi_task = ZavdanniaModel(description=description, schedule_for=schedule_for)
        self.session.add(novyi_task)
        self.session.commit()
        self.session.refresh(novyi_task)
        return novyi_task

    def otrymaty_za_id(self, task_id: UUID) -> ZavdanniaModel:
        task = self.session.get(ZavdanniaModel, task_id)
        if task is None:
            raise KeyError(f"Zavdannia z id {task_id} ne znaideno")
        return task

    def otrymaty_vsi(self) -> list[ZavdanniaModel]:
        stmt = select(ZavdanniaModel).order_by(ZavdanniaModel.created_at)
        return list(self.session.scalars(stmt).all())

    def vidfiltruvaty_za_statusom(self, status: StatusZavdannia) -> list[ZavdanniaModel]:
        stmt = (
            select(ZavdanniaModel)
            .where(ZavdanniaModel.status == status)
            .order_by(ZavdanniaModel.created_at)
        )
        return list(self.session.scalars(stmt).all())

    def zminyty_status(self, task_id: UUID, novyi_status: StatusZavdannia) -> ZavdanniaModel:
        task = self.otrymaty_za_id(task_id)
        task.status = novyi_status
        self.session.commit()
        self.session.refresh(task)
        return task

    def redahuvaty_zavdannia(
        self,
        task_id: UUID,
        new_description: str | None = None,
        new_schedule_for: datetime | None = None,
    ) -> ZavdanniaModel:
        task = self.otrymaty_za_id(task_id)
        if new_description is not None and new_description.strip():
            task.description = new_description.strip()
        if new_schedule_for is not None:
            task.schedule_for = new_schedule_for
        self.session.commit()
        self.session.refresh(task)
        return task

    def vydalyty_zavdannia(self, task_id: UUID) -> bool:
        task = self.otrymaty_za_id(task_id)
        self.session.delete(task)
        self.session.commit()
        return True