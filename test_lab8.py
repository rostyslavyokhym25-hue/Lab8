import io
import os
import unittest
from contextlib import redirect_stdout
from datetime import datetime
from unittest.mock import patch
from uuid import uuid4

from sqlalchemy import create_engine
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import sessionmaker

from controller import KontrolerZavdan
from database import Baza
from models import StatusZavdannia
from repository import RepozytoriiZavdan
from view import KonsolnyiVyvid


def stvoryty_testovyi_engine():
    test_pg_url = os.getenv(
        "TEST_DATABASE_URL",
        "postgresql+psycopg2://test_user:password@localhost:5443/test_db",
    )
    try:
        pg_engine = create_engine(test_pg_url)
        with pg_engine.connect():
            pass
        return pg_engine
    except OperationalError:
        return create_engine("sqlite:///:memory:")


class TestyIntehratsiiniRepoTaKontroler(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = stvoryty_testovyi_engine()
        cls.TestSession = sessionmaker(bind=cls.engine, autoflush=False, autocommit=False)

    def setUp(self):
        Baza.metadata.drop_all(bind=self.engine)
        Baza.metadata.create_all(bind=self.engine)
        self.session = self.TestSession()
        self.repo = RepozytoriiZavdan(self.session)
        self.vyvid = KonsolnyiVyvid()
        self.kontroler = KontrolerZavdan(self.repo, self.vyvid)
        self.dt = datetime(2026, 12, 1, 14, 30)

    def tearDown(self):
        self.session.close()

    def test_stvoryty_ta_otrymaty_zavdannia_v_bd(self):
        task = self.repo.stvoryty_zavdannia("Pidkliuchyty PostgreSQL", self.dt)
        self.assertIsNotNone(task.id)
        self.assertEqual(task.status, StatusZavdannia.TODO)

        z_bazy = self.repo.otrymaty_za_id(task.id)
        self.assertEqual(z_bazy.description, "Pidkliuchyty PostgreSQL")
        self.assertEqual(z_bazy.schedule_for, self.dt)

    def test_zminyty_status_v_bd(self):
        task = self.repo.stvoryty_zavdannia("Test statusu v BD", self.dt)
        self.repo.zminyty_status(task.id, StatusZavdannia.IN_PROGRESS)
        self.assertEqual(self.repo.otrymaty_za_id(task.id).status, StatusZavdannia.IN_PROGRESS)

        self.repo.zminyty_status(task.id, StatusZavdannia.DONE)
        self.assertEqual(self.repo.otrymaty_za_id(task.id).status, StatusZavdannia.DONE)

    def test_redahuvaty_zavdannia_v_bd(self):
        task = self.repo.stvoryty_zavdannia("Staryi tekst", self.dt)
        nova_data = datetime(2026, 12, 10, 18, 0)
        self.repo.redahuvaty_zavdannia(task.id, new_description="Novyi tekst", new_schedule_for=nova_data)

        onovlene = self.repo.otrymaty_za_id(task.id)
        self.assertEqual(onovlene.description, "Novyi tekst")
        self.assertEqual(onovlene.schedule_for, nova_data)

    def test_vidfiltruvaty_za_statusom_v_bd(self):
        t1 = self.repo.stvoryty_zavdannia("Task 1", self.dt)
        t2 = self.repo.stvoryty_zavdannia("Task 2", self.dt)
        self.repo.zminyty_status(t2.id, StatusZavdannia.DONE)

        todo_tasks = self.repo.vidfiltruvaty_za_statusom(StatusZavdannia.TODO)
        done_tasks = self.repo.vidfiltruvaty_za_statusom(StatusZavdannia.DONE)
        self.assertEqual(len(todo_tasks), 1)
        self.assertEqual(todo_tasks[0].id, t1.id)
        self.assertEqual(len(done_tasks), 1)
        self.assertEqual(done_tasks[0].id, t2.id)

    def test_vydalyty_zavdannia_z_bd(self):
        task = self.repo.stvoryty_zavdannia("Na vydalennia", self.dt)
        self.assertTrue(self.repo.vydalyty_zavdannia(task.id))
        self.assertEqual(len(self.repo.otrymaty_vsi()), 0)
        with self.assertRaises(KeyError):
            self.repo.otrymaty_za_id(task.id)

    def test_pomylka_neisnuiuchyi_id(self):
        with self.assertRaises(KeyError):
            self.repo.otrymaty_za_id(uuid4())

    def test_intehratsiinyi_stsenarii_kontroler_bd(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.kontroler.obroboty_stvorennya("Intehratsiinyi test", "2026-12-20 11:00")
            task = self.repo.otrymaty_vsi()[0]
            tid = str(task.id)

            self.kontroler.obroboty_zminu_statusu(tid, "InProgress")
            self.kontroler.obroboty_redahuvannia(tid, "Onovlenyi intehratsiinyi test", "2026-12-21 15:30")
            self.kontroler.obroboty_pokaz_za_id(tid)
            self.kontroler.obroboty_filtr_za_statusom("InProgress")
            self.kontroler.obroboty_pokaz_vsikh()
            self.kontroler.obroboty_vydalennia(tid)
            self.kontroler.obroboty_pokaz_vsikh()

        output = buf.getvalue()
        self.assertIn("Zavdannia stvoreno!", output)
        self.assertIn("Onovlenyi intehratsiin...", output)
        self.assertIn("Spysok zavdan porozhnii.", output)

    def test_validatsiia_ta_tsykl_meniu(self):
        with self.assertRaises(ValueError):
            self.kontroler.obroboty_stvorennya("   ", "2026-12-10 10:00")

        inputs = [
            "1", "Zavdannia z meniu", "2026-12-25 10:00",
            "5",
            "0",
        ]
        buf = io.StringIO()
        with patch("builtins.input", side_effect=inputs), redirect_stdout(buf):
            self.kontroler.zapustyty_tsykl()

        output = buf.getvalue()
        self.assertIn("Zavdannia z meniu", output)
        self.assertIn("Zavershennia roboty.", output)


if __name__ == "__main__":
    unittest.main()