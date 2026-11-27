from models import ZavdanniaModel


class KonsolnyiVyvid:
    def pokazaty_meniu(self) -> None:
        print("\n=== TODO LIST (PostgreSQL + Repository) ===")
        print("1. Stvoryty zavdannia")
        print("2. Zminyty status zavdannia (InProgress / Done)")
        print("3. Vydalyty zavdannia")
        print("4. Zminyty zavdannia (opys abo chas)")
        print("5. Vidobrazyty spysok vsikh zavdan")
        print("6. Vidfiltruvaty zavdannia za statusom")
        print("7. Vidobrazyty zavdannia za ID")
        print("0. Vykhid")

    def pokazaty_tablytsiu(self, zavdannia_list: list[ZavdanniaModel]) -> None:
        if not zavdannia_list:
            print("Spysok zavdan porozhnii.")
            return

        header = (
            f"{'ID':<36} | {'Opys':<25} | {'Status':<11} | "
            f"{'Stvoreno':<16} | {'Zaplanovano na':<16}"
        )
        separator = "-" * len(header)
        print(separator)
        print(header)
        print(separator)

        for task in zavdannia_list:
            created_str = task.created_at.strftime("%Y-%m-%d %H:%M")
            schedule_str = task.schedule_for.strftime("%Y-%m-%d %H:%M")
            desc_short = (task.description[:22] + "...") if len(task.description) > 25 else task.description
            print(
                f"{str(task.id):<36} | {desc_short:<25} | {task.status.value:<11} | "
                f"{created_str:<16} | {schedule_str:<16}"
            )
        print(separator)

    def pokazaty_povidomlennia(self, text: str) -> None:
        print(text)

    def pokazaty_pomylku(self, text: str) -> None:
        print(f"[POMYLKA]: {text}")