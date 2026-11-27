"""Практическое задание: «Регистрация на учебные курсы» (Tkinter)."""

import csv
import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_CSV_PATH = os.path.join(BASE_DIR, "students.csv")

BG_COLOR = "#F4F6F9"
CARD_BG = "#FFFFFF"
ACCENT_COLOR = "#2563EB"
DANGER_COLOR = "#DC2626"
TEXT_COLOR = "#1F2937"

COURSES = [
    "Основы Python",
    "Разработка приложений в Tkinter",
    "Веб-разработка",
    "Работа с базами данных",
    "Компьютерная графика",
]

STUDY_FORMS = [
    "очное обучение",
    "дистанционное обучение",
    "смешанный формат",
]

EXTRA_OPTIONS = [
    "получение сертификата",
    "доступ к видеозаписям",
    "дополнительные практические занятия",
]


def validate_student_data(
    full_name: str,
    age_str: str,
    phone: str,
    email: str,
    institution: str,
    course: str,
    study_form: str,
) -> tuple[bool, str, int | None]:
    """Проверяет корректность введённых данных студента."""
    if not full_name.strip():
        return False, "Заполните поле «Ф. И. О.».", None
    if not age_str.strip():
        return False, "Заполните поле «Возраст».", None
    if not phone.strip():
        return False, "Заполните поле «Номер телефона».", None
    if not email.strip():
        return False, "Заполните поле «Электронная почта».", None
    if not institution.strip():
        return False, "Заполните поле «Учебное заведение».", None

    try:
        age = int(age_str.strip())
    except ValueError:
        return False, "Возраст должен быть целым числом.", None

    if age < 14 or age > 80:
        return False, "Возраст должен находиться в диапазоне от 14 до 80 лет.", None

    clean_phone = phone.strip()
    if not all(ch.isdigit() or ch == "+" for ch in clean_phone) or not any(
        ch.isdigit() for ch in clean_phone
    ):
        return (
            False,
            "Номер телефона должен состоять только из цифр и символа '+'.",
            None,
        )
    if clean_phone.count("+") > 1 or ("+" in clean_phone and not clean_phone.startswith("+")):
        return (
            False,
            "Символ '+' в номере телефона может находиться только в начале номера.",
            None,
        )

    clean_email = email.strip()
    if "@" not in clean_email or "." not in clean_email or " " in clean_email:
        return (
            False,
            "Электронная почта должна содержать символы '@' и '.' без пробелов.",
            None,
        )

    if course not in COURSES:
        return False, "Выберите учебный курс из списка.", None

    if study_form not in STUDY_FORMS:
        return False, "Выберите форму обучения.", None

    return True, "", age


def build_summary_text(record: dict) -> str:
    """Формирует текстовую сводку по записи студента."""
    extras = ", ".join(record["extras"]) if record["extras"] else "не выбраны"
    return (
        f"Ф. И. О.: {record['full_name']}\n"
        f"Возраст: {record['age']}\n"
        f"Телефон: {record['phone']}\n"
        f"Электронная почта: {record['email']}\n"
        f"Учебное заведение: {record['institution']}\n"
        f"Курс: {record['course']}\n"
        f"Форма обучения: {record['study_form']}\n"
        f"Дополнительные возможности: {extras}"
    )


def save_records_to_csv(file_path: str, records: list[dict]) -> None:
    """Сохраняет список студентов в CSV-файл."""
    fieldnames = [
        "Ф. И. О.",
        "Возраст",
        "Телефон",
        "Электронная почта",
        "Учебное заведение",
        "Курс",
        "Форма обучения",
        "Дополнительные возможности",
    ]
    with open(file_path, mode="w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames, delimiter=";")
        writer.writeheader()
        for rec in records:
            extras = ", ".join(rec["extras"]) if rec["extras"] else "Нет"
            writer.writerow(
                {
                    "Ф. И. О.": rec["full_name"],
                    "Возраст": rec["age"],
                    "Телефон": rec["phone"],
                    "Электронная почта": rec["email"],
                    "Учебное заведение": rec["institution"],
                    "Курс": rec["course"],
                    "Форма обучения": rec["study_form"],
                    "Дополнительные возможности": extras,
                }
            )


class CourseRegistrationApp:
    """Главное приложение регистрации на учебные курсы."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Регистрация на учебные курсы")
        self.root.geometry("1020x660")
        self.root.minsize(650, 500)
        self.root.configure(bg=BG_COLOR)

        self.students: list[dict] = []
        self.next_id = 1

        self._configure_styles()
        self._init_variables()
        self._build_ui()

    def _configure_styles(self) -> None:
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("TCombobox", padding=4)
        style.configure("Treeview", rowheight=26, font=("Segoe UI", 9))
        style.configure(
            "Treeview.Heading",
            font=("Segoe UI", 9, "bold"),
            background="#E5E7EB",
            foreground=TEXT_COLOR,
        )

    def _init_variables(self) -> None:
        self.full_name_var = tk.StringVar()
        self.age_var = tk.StringVar()
        self.phone_var = tk.StringVar()
        self.email_var = tk.StringVar()
        self.institution_var = tk.StringVar()
        self.course_var = tk.StringVar()
        self.study_form_var = tk.StringVar(value="")
        self.search_var = tk.StringVar()
        self.extra_vars = {opt: tk.BooleanVar(value=False) for opt in EXTRA_OPTIONS}

    def _build_ui(self) -> None:
        header = tk.Frame(self.root, bg=BG_COLOR, padx=16, pady=10)
        header.pack(fill="x")
        tk.Label(
            header,
            text="Регистрация на учебные курсы",
            font=("Segoe UI", 16, "bold"),
            bg=BG_COLOR,
            fg=TEXT_COLOR,
        ).pack(anchor="w")

        main_container = tk.Frame(self.root, bg=BG_COLOR, padx=16, pady=4)
        main_container.pack(fill="both", expand=True)
        main_container.columnconfigure(0, weight=0)
        main_container.columnconfigure(1, weight=1)
        main_container.rowconfigure(0, weight=1)

        left_panel = tk.Frame(main_container, bg=BG_COLOR)
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        right_panel = tk.Frame(main_container, bg=BG_COLOR)
        right_panel.grid(row=0, column=1, sticky="nsew")
        right_panel.rowconfigure(1, weight=1)
        right_panel.columnconfigure(0, weight=1)

        self._build_student_block(left_panel)
        self._build_course_block(left_panel)
        self._build_form_block(left_panel)
        self._build_extras_block(left_panel)
        self._build_form_buttons(left_panel)

        self._build_search_block(right_panel)
        self._build_table_block(right_panel)
        self._build_action_buttons(right_panel)

    def _build_student_block(self, parent: tk.Widget) -> None:
        frame = tk.LabelFrame(
            parent,
            text="Данные студента",
            font=("Segoe UI", 10, "bold"),
            bg=CARD_BG,
            fg=TEXT_COLOR,
            padx=12,
            pady=8,
        )
        frame.pack(fill="x", pady=(0, 8))

        fields = [
            ("Ф. И. О.*:", self.full_name_var),
            ("Возраст (14–80)*:", self.age_var),
            ("Телефон*:", self.phone_var),
            ("Электронная почта*:", self.email_var),
            ("Учебное заведение*:", self.institution_var),
        ]
        for row_idx, (label_text, var) in enumerate(fields):
            tk.Label(
                frame,
                text=label_text,
                font=("Segoe UI", 9),
                bg=CARD_BG,
                fg=TEXT_COLOR,
                anchor="w",
            ).grid(row=row_idx, column=0, sticky="w", pady=3, padx=(0, 8))
            tk.Entry(
                frame,
                textvariable=var,
                font=("Segoe UI", 9),
                width=30,
                relief="solid",
                bd=1,
            ).grid(row=row_idx, column=1, sticky="ew", pady=3)
        frame.columnconfigure(1, weight=1)

    def _build_course_block(self, parent: tk.Widget) -> None:
        frame = tk.LabelFrame(
            parent,
            text="Учебный курс",
            font=("Segoe UI", 10, "bold"),
            bg=CARD_BG,
            fg=TEXT_COLOR,
            padx=12,
            pady=8,
        )
        frame.pack(fill="x", pady=(0, 8))

        tk.Label(
            frame,
            text="Выберите курс*:",
            font=("Segoe UI", 9),
            bg=CARD_BG,
            fg=TEXT_COLOR,
        ).pack(anchor="w")

        self.course_combo = ttk.Combobox(
            frame,
            textvariable=self.course_var,
            values=COURSES,
            state="readonly",
            font=("Segoe UI", 9),
        )
        self.course_combo.pack(fill="x", pady=(4, 0))

    def _build_form_block(self, parent: tk.Widget) -> None:
        frame = tk.LabelFrame(
            parent,
            text="Форма обучения*",
            font=("Segoe UI", 10, "bold"),
            bg=CARD_BG,
            fg=TEXT_COLOR,
            padx=12,
            pady=6,
        )
        frame.pack(fill="x", pady=(0, 8))

        for form in STUDY_FORMS:
            tk.Radiobutton(
                frame,
                text=form.capitalize(),
                variable=self.study_form_var,
                value=form,
                font=("Segoe UI", 9),
                bg=CARD_BG,
                fg=TEXT_COLOR,
                activebackground=CARD_BG,
                selectcolor=CARD_BG,
            ).pack(anchor="w")

    def _build_extras_block(self, parent: tk.Widget) -> None:
        frame = tk.LabelFrame(
            parent,
            text="Дополнительные возможности",
            font=("Segoe UI", 10, "bold"),
            bg=CARD_BG,
            fg=TEXT_COLOR,
            padx=12,
            pady=6,
        )
        frame.pack(fill="x", pady=(0, 10))

        for opt in EXTRA_OPTIONS:
            tk.Checkbutton(
                frame,
                text=opt.capitalize(),
                variable=self.extra_vars[opt],
                font=("Segoe UI", 9),
                bg=CARD_BG,
                fg=TEXT_COLOR,
                activebackground=CARD_BG,
                selectcolor=CARD_BG,
            ).pack(anchor="w")

    def _build_form_buttons(self, parent: tk.Widget) -> None:
        btn_frame = tk.Frame(parent, bg=BG_COLOR)
        btn_frame.pack(fill="x")

        tk.Button(
            btn_frame,
            text="Зарегистрироваться",
            command=self.register_student,
            font=("Segoe UI", 10, "bold"),
            bg=ACCENT_COLOR,
            fg="#FFFFFF",
            activebackground="#1D4ED8",
            activeforeground="#FFFFFF",
            relief="flat",
            padx=12,
            pady=7,
            cursor="hand2",
        ).pack(side="left", fill="x", expand=True, padx=(0, 6))

        tk.Button(
            btn_frame,
            text="Очистить форму",
            command=self.clear_form,
            font=("Segoe UI", 9),
            bg="#E5E7EB",
            fg=TEXT_COLOR,
            relief="flat",
            padx=10,
            pady=7,
            cursor="hand2",
        ).pack(side="left")

    def _build_search_block(self, parent: tk.Widget) -> None:
        search_frame = tk.LabelFrame(
            parent,
            text="Поиск студентов",
            font=("Segoe UI", 10, "bold"),
            bg=CARD_BG,
            fg=TEXT_COLOR,
            padx=12,
            pady=8,
        )
        search_frame.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        search_frame.columnconfigure(1, weight=1)

        tk.Label(
            search_frame,
            text="Ф. И. О. или курс:",
            font=("Segoe UI", 9),
            bg=CARD_BG,
            fg=TEXT_COLOR,
        ).grid(row=0, column=0, padx=(0, 8))

        search_entry = tk.Entry(
            search_frame,
            textvariable=self.search_var,
            font=("Segoe UI", 9),
            relief="solid",
            bd=1,
        )
        search_entry.grid(row=0, column=1, sticky="ew", padx=(0, 8))
        search_entry.bind("<KeyRelease>", lambda _e: self.refresh_table())

        tk.Button(
            search_frame,
            text="Сбросить",
            command=self.reset_search,
            font=("Segoe UI", 9),
            bg="#E5E7EB",
            fg=TEXT_COLOR,
            relief="flat",
            padx=10,
            pady=3,
            cursor="hand2",
        ).grid(row=0, column=2)

    def _build_table_block(self, parent: tk.Widget) -> None:
        table_frame = tk.LabelFrame(
            parent,
            text="Зарегистрированные студенты",
            font=("Segoe UI", 10, "bold"),
            bg=CARD_BG,
            fg=TEXT_COLOR,
            padx=10,
            pady=8,
        )
        table_frame.grid(row=1, column=0, sticky="nsew", pady=(0, 10))
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        columns = ("full_name", "age", "course", "study_form", "phone")
        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse",
        )
        headings = {
            "full_name": ("Ф. И. О.", 180),
            "age": ("Возраст", 70),
            "course": ("Курс", 170),
            "study_form": ("Форма обучения", 130),
            "phone": ("Телефон", 120),
        }
        for col, (title, width) in headings.items():
            self.tree.heading(col, text=title)
            anchor = "center" if col == "age" else "w"
            self.tree.column(col, width=width, minwidth=60, anchor=anchor)

        y_scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        x_scroll = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")

    def _build_action_buttons(self, parent: tk.Widget) -> None:
        actions = tk.Frame(parent, bg=BG_COLOR)
        actions.grid(row=2, column=0, sticky="ew", pady=(0, 8))

        buttons = [
            ("Показать подробности", self.show_details, "#0284C7", "#FFFFFF"),
            ("Удалить выбранную запись", self.delete_selected, DANGER_COLOR, "#FFFFFF"),
            ("Сохранить в файл", self.export_to_file, "#059669", "#FFFFFF"),
            ("Закрыть программу", self.close_app, "#4B5563", "#FFFFFF"),
        ]
        for idx, (text, cmd, bg, fg) in enumerate(buttons):
            tk.Button(
                actions,
                text=text,
                command=cmd,
                font=("Segoe UI", 9, "bold"),
                bg=bg,
                fg=fg,
                relief="flat",
                padx=10,
                pady=6,
                cursor="hand2",
            ).pack(side="left", padx=(0 if idx == 0 else 6, 0))

    def register_student(self) -> None:
        """Проверяет форму и регистрирует студента."""
        full_name = self.full_name_var.get().strip()
        age_str = self.age_var.get().strip()
        phone = self.phone_var.get().strip()
        email = self.email_var.get().strip()
        institution = self.institution_var.get().strip()
        course = self.course_var.get().strip()
        study_form = self.study_form_var.get().strip()

        is_valid, err_msg, parsed_age = validate_student_data(
            full_name, age_str, phone, email, institution, course, study_form
        )
        if not is_valid or parsed_age is None:
            messagebox.showerror("Ошибка ввода данных", err_msg)
            return

        selected_extras = [opt for opt, var in self.extra_vars.items() if var.get()]
        record = {
            "id": self.next_id,
            "full_name": full_name,
            "age": parsed_age,
            "phone": phone,
            "email": email,
            "institution": institution,
            "course": course,
            "study_form": study_form,
            "extras": selected_extras,
        }
        self.next_id += 1
        self.students.append(record)
        self.refresh_table()

        summary = build_summary_text(record)
        messagebox.showinfo("Успешная регистрация", f"Студент успешно зарегистрирован!\n\n{summary}")
        self.clear_form()

    def clear_form(self) -> None:
        """Очищает все поля ввода формы."""
        self.full_name_var.set("")
        self.age_var.set("")
        self.phone_var.set("")
        self.email_var.set("")
        self.institution_var.set("")
        self.course_var.set("")
        self.study_form_var.set("")
        for var in self.extra_vars.values():
            var.set(False)

    def reset_search(self) -> None:
        """Сбрасывает строку поиска и отображает все записи."""
        self.search_var.set("")
        self.refresh_table()

    def refresh_table(self) -> None:
        """Обновляет таблицу студентов с учётом поискового запроса."""
        for item in self.tree.get_children():
            self.tree.delete(item)

        query = self.search_var.get().strip().casefold()
        for rec in self.students:
            if query:
                in_name = query in rec["full_name"].casefold()
                in_course = query in rec["course"].casefold()
                if not (in_name or in_course):
                    continue
            self.tree.insert(
                "",
                "end",
                iid=str(rec["id"]),
                values=(
                    rec["full_name"],
                    rec["age"],
                    rec["course"],
                    rec["study_form"],
                    rec["phone"],
                ),
            )

    def _get_selected_record(self) -> dict | None:
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите запись в таблице.")
            return None
        record_id = int(selection[0])
        for rec in self.students:
            if rec["id"] == record_id:
                return rec
        return None

    def show_details(self) -> None:
        """Показывает подробную информацию о выбранном студенте."""
        record = self._get_selected_record()
        if record is None:
            return
        messagebox.showinfo("Подробная информация", build_summary_text(record))

    def delete_selected(self) -> None:
        """Удаляет выбранного студента после подтверждения."""
        record = self._get_selected_record()
        if record is None:
            return
        confirmed = messagebox.askyesno(
            "Подтверждение удаления",
            f"Вы действительно хотите удалить запись студента «{record['full_name']}»?",
        )
        if not confirmed:
            return
        self.students = [s for s in self.students if s["id"] != record["id"]]
        self.refresh_table()

    def export_to_file(self) -> None:
        """Сохраняет список студентов в CSV-файл."""
        if not self.students:
            messagebox.showwarning("Предупреждение", "Список студентов пуст. Нечего сохранять.")
            return

        file_path = filedialog.asksaveasfilename(
            title="Сохранить список студентов",
            initialdir=BASE_DIR,
            initialfile="students.csv",
            defaultextension=".csv",
            filetypes=[("CSV файлы", "*.csv"), ("Текстовые файлы", "*.txt"), ("Все файлы", "*.*")],
        )
        if not file_path:
            return

        try:
            save_records_to_csv(file_path, self.students)
        except OSError as exc:
            messagebox.showerror("Ошибка сохранения", f"Не удалось сохранить файл:\n{exc}")
            return

        messagebox.showinfo("Сохранение завершено", f"Данные успешно сохранены в файл:\n{file_path}")

    def close_app(self) -> None:
        """Закрывает приложение."""
        if messagebox.askyesno("Выход", "Закрыть программу?"):
            self.root.destroy()


def main() -> None:
    root = tk.Tk()
    CourseRegistrationApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
