from datetime import datetime
from uuid import UUID

from database import Baza, SessionLocal, engine
from models import StatusZavdannia
from repository import RepozytoriiZavdan
from view import KonsolnyiVyvid


class KontrolerZavdan:
    DATE_FORMAT = "%Y-%m-%d %H:%M"

    def __init__(self, repo: RepozytoriiZavdan, view: KonsolnyiVyvid):
        self.repo = repo
        self.view = view

    def rozparsyty_datu(self, date_str: str) -> datetime:
        return datetime.strptime(date_str.strip(), self.DATE_FORMAT)

    def rozparsyty_id(self, id_str: str) -> UUID:
        return UUID(id_str.strip())

    def rozparsyty_status(self, status_str: str) -> StatusZavdannia:
        cleaned = status_str.strip().lower()
        mapping = {
            "todo": StatusZavdannia.TODO,
            "inprogress": StatusZavdannia.IN_PROGRESS,
            "in_progress": StatusZavdannia.IN_PROGRESS,
            "done": StatusZavdannia.DONE,
        }
        if cleaned not in mapping:
            raise ValueError("Nevirnyi status. Dostupni: ToDo, InProgress, Done")
        return mapping[cleaned]

    def obroboty_stvorennya(self, description: str, schedule_str: str) -> None:
        if not description.strip():
            raise ValueError("Opys zavdannia ne mozhe buty porozhnim")
        schedule_dt = self.rozparsyty_datu(schedule_str)
        task = self.repo.stvoryty_zavdannia(description.strip(), schedule_dt)
        self.view.pokazaty_povidomlennia(f"Zavdannia stvoreno! ID: {task.id}")

    def obroboty_zminu_statusu(self, id_str: str, status_str: str) -> None:
        task_id = self.rozparsyty_id(id_str)
        status = self.rozparsyty_status(status_str)
        if status == StatusZavdannia.TODO:
            raise ValueError("Zminyty status mozhna tilky na InProgress abo Done")
        task = self.repo.zminyty_status(task_id, status)
        self.view.pokazaty_povidomlennia(f"Status onovleno na {task.status.value}")

    def obroboty_vydalennia(self, id_str: str) -> None:
        task_id = self.rozparsyty_id(id_str)
        self.repo.vydalyty_zavdannia(task_id)
        self.view.pokazaty_povidomlennia("Zavdannia vydaleno.")

    def obroboty_redahuvannia(self, id_str: str, new_desc: str, new_date_str: str) -> None:
        task_id = self.rozparsyty_id(id_str)
        parsed_date = self.rozparsyty_datu(new_date_str) if new_date_str.strip() else None
        desc_val = new_desc if new_desc.strip() else None
        self.repo.redahuvaty_zavdannia(task_id, new_description=desc_val, new_schedule_for=parsed_date)
        self.view.pokazaty_povidomlennia("Zavdannia onovleno.")

    def obroboty_pokaz_vsikh(self) -> None:
        tasks = self.repo.otrymaty_vsi()
        self.view.pokazaty_tablytsiu(tasks)

    def obroboty_filtr_za_statusom(self, status_str: str) -> None:
        status = self.rozparsyty_status(status_str)
        tasks = self.repo.vidfiltruvaty_za_statusom(status)
        self.view.pokazaty_tablytsiu(tasks)

    def obroboty_pokaz_za_id(self, id_str: str) -> None:
        task_id = self.rozparsyty_id(id_str)
        task = self.repo.otrymaty_za_id(task_id)
        self.view.pokazaty_tablytsiu([task])

    def zapustyty_tsykl(self) -> None:
        while True:
            self.view.pokazaty_meniu()
            vybir = input("Oberit diiu (0-7): ").strip()

            try:
                if vybir == "1":
                    desc = input("Vvedit opys zavdannia: ")
                    sched = input("Vvedit datu ta chas (YYYY-MM-DD HH:MM): ")
                    self.obroboty_stvorennya(desc, sched)
                elif vybir == "2":
                    t_id = input("Vvedit ID zavdannia: ")
                    st = input("Vvedit novyi status (InProgress / Done): ")
                    self.obroboty_zminu_statusu(t_id, st)
                elif vybir == "3":
                    t_id = input("Vvedit ID zavdannia dlia vydalennia: ")
                    self.obroboty_vydalennia(t_id)
                elif vybir == "4":
                    t_id = input("Vvedit ID zavdannia dlia zminy: ")
                    new_desc = input("Novyi opys (Enter shchob zalyshyty): ")
                    new_sched = input("Nova data YYYY-MM-DD HH:MM (Enter shchob zalyshyty): ")
                    self.obroboty_redahuvannia(t_id, new_desc, new_sched)
                elif vybir == "5":
                    self.obroboty_pokaz_vsikh()
                elif vybir == "6":
                    st = input("Vvedit status dlia filtru (ToDo / InProgress / Done): ")
                    self.obroboty_filtr_za_statusom(st)
                elif vybir == "7":
                    t_id = input("Vvedit ID zavdannia: ")
                    self.obroboty_pokaz_za_id(t_id)
                elif vybir == "0":
                    self.view.pokazaty_povidomlennia("Zavershennia roboty.")
                    break
                else:
                    self.view.pokazaty_pomylku("Nevirnyi punkt meniu.")
            except (ValueError, KeyError) as err:
                self.view.pokazaty_pomylku(str(err))


if __name__ == "__main__":
    Baza.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        repo = RepozytoriiZavdan(session)
        vyvid = KonsolnyiVyvid()
        kontroler = KontrolerZavdan(repo, vyvid)
        kontroler.zapustyty_tsykl()