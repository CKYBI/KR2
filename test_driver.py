
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import importlib.util
import os
from datetime import datetime


# Встроенное описание тестов
TESTS = [
    {
        "name": "Проверка сложения",
        "function": "add",
        "args": [2, 3],
        "expected": 5
    },
    {
        "name": "Проверка умножения",
        "function": "multiply",
        "args": [4, 5],
        "expected": 20
    },
    {
        "name": "Проверка чётного числа",
        "function": "is_even",
        "args": [8],
        "expected": True
    },
    {
        "name": "Проверка нечётного числа",
        "function": "is_even",
        "args": [7],
        "expected": False
    },
    {
        "name": "Проверка приветствия",
        "function": "greet",
        "args": ["Карина"],
        "expected": "Привет, Карина"
    },
    {
        "name": "Сложение с отрицательным числом",
        "function": "add",
        "args": [-5, 3],
        "expected": -2
    }
]


class TestDriver:

    def __init__(self, root):
        self.root = root
        self.root.title("Тестовый драйвер")
        self.root.geometry("680x560")
        self.root.resizable(False, False)

        self.module_path = ""
        self.results = []

        self.create_interface()

    def create_interface(self):

        main = ttk.Frame(self.root, padding=12)
        main.pack(fill="both", expand=True)

        # Выбор модуля
        ttk.Label(
            main, text="Имя модуля:"
        ).pack(anchor="w")

        module_frame = ttk.Frame(main)
        module_frame.pack(fill="x", pady=5)

        self.module_entry = ttk.Entry(module_frame)
        self.module_entry.pack(
            side="left", fill="x", expand=True
        )

        ttk.Button(
            module_frame,
            text="Выбрать файл",
            command=self.select_module
        ).pack(side="left", padx=5)

        # Описание задания
        ttk.Label(
            main, text="Задание:"
        ).pack(anchor="w", pady=(10, 4))

        self.task_text = tk.Text(
            main,
            height=7,
            wrap="word",
            font=("Arial", 10)
        )
        self.task_text.pack(fill="x")

        self.task_text.insert(
            "1.0",
            "Необходимо выполнить автоматизированное "
            "тестирование программного модуля.\n\n"
            "Тестовый драйвер проверяет работу функций "
            "сложения, умножения, определения чётности "
            "числа и формирования приветствия.\n\n"
            "Для проверки выберите файл с исходным кодом "
            "программы и нажмите кнопку проверки."
        )

        self.task_text.config(state="disabled")

        # Результаты тестов
        ttk.Label(
            main, text="Результаты тестов:"
        ).pack(anchor="w", pady=(12, 4))

        result_frame = ttk.Frame(main)
        result_frame.pack(fill="both", expand=True)

        self.result_text = tk.Text(
            result_frame,
            height=12,
            wrap="word",
            font=("Arial", 10),
            state="disabled"
        )
        self.result_text.pack(
            side="left", fill="both", expand=True
        )

        scrollbar = ttk.Scrollbar(
            result_frame,
            command=self.result_text.yview
        )
        scrollbar.pack(side="right", fill="y")

        self.result_text.config(
            yscrollcommand=scrollbar.set
        )

        self.result_text.tag_config(
            "success", foreground="green"
        )
        self.result_text.tag_config(
            "error", foreground="red"
        )
        self.result_text.tag_config(
            "info", foreground="blue"
        )

        # Кнопки
        buttons = ttk.Frame(main)
        buttons.pack(fill="x", pady=(12, 0))

        ttk.Button(
            buttons,
            text="Далее",
            command=self.select_module
        ).pack(side="left")

        ttk.Button(
            buttons,
            text="Проверить решение",
            command=self.check_solution
        ).pack(side="left", padx=8)

        ttk.Button(
            buttons,
            text="Закрыть",
            command=self.root.destroy
        ).pack(side="right")

    # Выбор проверяемого файла
    def select_module(self):

        path = filedialog.askopenfilename(
            title="Выберите файл с решением",
            filetypes=[
                ("Python файлы", "*.py"),
                ("Все файлы", "*.*")
            ]
        )

        if path:
            self.module_path = path

            self.module_entry.delete(0, tk.END)
            self.module_entry.insert(0, path)

    # Вывод результатов
    def add_result(self, text, tag=None):

        self.result_text.config(state="normal")

        self.result_text.insert(
            tk.END, text + "\n", tag
        )

        self.result_text.see(tk.END)
        self.result_text.config(state="disabled")

    # Проверка решения
    def check_solution(self):

        module_path = self.module_entry.get().strip()

        if not module_path or not os.path.isfile(module_path):
            messagebox.showerror(
                "Ошибка",
                "Сначала выберите файл с решением!"
            )
            return

        self.result_text.config(state="normal")
        self.result_text.delete("1.0", tk.END)
        self.result_text.config(state="disabled")

        try:
            # Загрузка проверяемого модуля
            spec = importlib.util.spec_from_file_location(
                "tested_module", module_path
            )

            if spec is None or spec.loader is None:
                raise ImportError("Не удалось загрузить модуль")

            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            self.add_result(
                "Начало тестирования...\n", "info"
            )

            self.results = []

            # Выполнение встроенных тестов
            for number, test in enumerate(TESTS, 1):

                name = test["name"]
                function_name = test["function"]
                args = test["args"]
                expected = test["expected"]

                try:
                    function = getattr(
                        module, function_name, None
                    )

                    if not callable(function):
                        raise AttributeError(
                            f"Функция {function_name} не найдена"
                        )

                    actual = function(*args)

                    if actual == expected:
                        status = "PASSED"

                        self.add_result(
                            f"Успех: {name}",
                            "success"
                        )

                    else:
                        status = "FAILED"

                        self.add_result(
                            f"Ошибка: Несоответствие ответов "
                            f"в тесте «{name}»",
                            "error"
                        )

                        self.add_result(
                            f"Ожидалось: {expected!r}; "
                            f"получено: {actual!r}"
                        )

                except Exception as error:

                    status = "ERROR"
                    actual = None

                    self.add_result(
                        f"Ошибка выполнения: {name}",
                        "error"
                    )

                    self.add_result(str(error), "error")

                self.results.append({
                    "name": name,
                    "function": function_name,
                    "status": status,
                    "expected": expected,
                    "actual": actual
                })

            # Подсчёт результатов
            passed = sum(
                r["status"] == "PASSED"
                for r in self.results
            )

            failed = sum(
                r["status"] == "FAILED"
                for r in self.results
            )

            errors = sum(
                r["status"] == "ERROR"
                for r in self.results
            )

            total = len(self.results)

            percentage = (
                passed / total * 100 if total else 0
            )

            self.add_result("\n" + "=" * 40, "info")
            self.add_result(
                f"Всего тестов: {total}", "info"
            )
            self.add_result(
                f"Успешно: {passed}", "success"
            )
            self.add_result(
                f"Не пройдено: {failed}", "error"
                if failed else "success"
            )
            self.add_result(
                f"Ошибок выполнения: {errors}", "error"
                if errors else "success"
            )
            self.add_result(
                f"Успешность: {percentage:.1f}%", "info"
            )

            self.save_report()

            messagebox.showinfo(
                "Тестирование завершено",
                f"Проверка завершена!\n\n"
                f"Успешно: {passed}\n"
                f"Не пройдено: {failed}\n"
                f"Ошибок выполнения: {errors}\n"
                f"Всего тестов: {total}\n\n"
                f"Отчёт сохранён в report.txt"
            )

        except Exception as error:

            self.add_result(
                f"Ошибка работы драйвера: {error}",
                "error"
            )

            messagebox.showerror(
                "Ошибка",
                str(error)
            )

    # Создание отчёта
    def save_report(self):

        passed = sum(
            r["status"] == "PASSED"
            for r in self.results
        )

        failed = sum(
            r["status"] == "FAILED"
            for r in self.results
        )

        errors = sum(
            r["status"] == "ERROR"
            for r in self.results
        )

        total = len(self.results)

        percentage = (
            passed / total * 100 if total else 0
        )

        lines = [
            "=" * 50,
            "ОТЧЁТ О РЕЗУЛЬТАТАХ ТЕСТИРОВАНИЯ",
            "=" * 50,
            f"Дата: {datetime.now():%d.%m.%Y %H:%M:%S}",
            f"Проверяемый файл: {self.module_path}",
            f"Всего тестов: {total}",
            f"Успешно: {passed}",
            f"Не пройдено: {failed}",
            f"Ошибки выполнения: {errors}",
            "-" * 50
        ]

        for i, result in enumerate(self.results, 1):

            lines.append(f"\nТест №{i}: {result['name']}")
            lines.append(f"Функция: {result['function']}")
            lines.append(f"Статус: {result['status']}")
            lines.append(
                f"Ожидалось: {result['expected']!r}"
            )
            lines.append(
                f"Получено: {result['actual']!r}"
            )

        lines.append("\n" + "=" * 50)
        lines.append(
            f"Успешность тестирования: {percentage:.1f}%"
        )

        report_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "report.txt"
        )

        with open(
            report_path, "w", encoding="utf-8"
        ) as file:
            file.write("\n".join(lines))


if __name__ == "__main__":

    root = tk.Tk()
    app = TestDriver(root)
    root.mainloop()
