import os, re
import json
import random

import customtkinter as ctk
from tkinter import messagebox

from quiz_editor import QuizEditor


ctk.set_appearance_mode("dark")


class QuizApp(ctk.CTk):
    QUESTION_TIME = 15

    def __init__(self):
        super().__init__()

        self.title("Учебный Квиз")
        self.geometry("720x600")
        self.resizable(False, False)

        self.bg_color = "#121212"
        self.text_color = "#EDEDED"
        self.secondary_color = "#A0A0A0"
        self.button_color = "#2C2C2C"
        self.button_hover = "#3A3A3A"
        self.accent_color = "#FF6B35"
        self.accent_hover = "#FF8255"
        self.success_color = "#4CAF50"
        self.error_color = "#E53935"

        self.configure(fg_color=self.bg_color)

        self.questions = []
        self.current_question = 0
        self.score = 0
        self.shuffled_questions = []

        self._timer_id = None
        self._time_left = 0
        self._answered = False

        self.protocol("WM_DELETE_WINDOW", self.on_close)

        self.show_start_screen()

    def get_list_quizzes(self):
        result = {}
        if os.path.isdir("quizzes"):
            for filename in sorted(os.listdir("quizzes")):
                if not filename.lower().endswith(".json"):
                    continue
                path = os.path.join("quizzes", filename)
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    title = data.get("title") if isinstance(data, dict) else None
                    if not isinstance(title, str) or not title.strip():
                        title = os.path.splitext(filename)[0]
                except (OSError, json.JSONDecodeError, UnicodeDecodeError):
                    title = os.path.splitext(filename)[0]
                result[title] = path

        return result

    def get_questions_from(self, path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)

            if not isinstance(data, dict):
                raise ValueError("корневой объект должен быть словарём")
            if not isinstance(data.get("title"), str) or not data["title"].strip():
                raise ValueError("отсутствует или пустует поле 'title'")
            if not isinstance(data.get("questions"), list):
                raise ValueError("field 'questions' должен быть списком")

            for q in data["questions"]:
                assert isinstance(q, dict) and "question" in q
                assert isinstance(q["options"], list) and len(q["options"]) >= 2
                assert "answer" in q and q["answer"] in q["options"]

            return data["questions"]
        except FileNotFoundError:
            messagebox.showerror("Ошибка", f"Файл не найден:\n{path}")
        except (json.JSONDecodeError, UnicodeDecodeError):
            messagebox.showerror("Ошибка", f"Неверный JSON:\n{path}")
        except (AssertionError, KeyError, TypeError, ValueError):
            messagebox.showerror("Ошибка", f"Неверная структура квиза:\n{path}")
        return []

    def open_editor(self):
        QuizEditor(self, on_saved=self.show_start_screen)

    def on_close(self):
        self.stop_timer()
        self.destroy()

    def clear_window(self):
        self.stop_timer()
        for widget in self.winfo_children():
            widget.destroy()

    def show_start_screen(self):
        self.clear_window()

        welcome_label = ctk.CTkLabel(
            self,
            text="Добро пожаловать\nв Квиз!",
            font=ctk.CTkFont(family="Segoe UI", size=28, weight="bold"),
            text_color=self.text_color,
            justify="center"
        )
        welcome_label.pack(pady=(70, 12))

        timer_label = ctk.CTkLabel(
            self,
            text=f"У вас будет {self.QUESTION_TIME} секунд на каждый вопрос",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color=self.secondary_color
        )
        timer_label.pack(pady=(0, 24))

        quizzes = self.get_list_quizzes()

        choose_quiz = ctk.CTkLabel(
            self,
            text="Выберите квиз:",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color=self.secondary_color
        )
        choose_quiz.pack(anchor="w", padx=140, pady=(0, 6))

        self.quiz_selector = ctk.CTkOptionMenu(
            self,
            values=list(quizzes.keys()) if quizzes else ["Нет доступных квизов"],
            width=440, height=42, corner_radius=10,
            fg_color=self.button_color,
            button_color=self.button_hover,
            button_hover_color=self.accent_color,
            text_color=self.text_color,
            font=ctk.CTkFont(family="Segoe UI", size=14)
        )
        self.quiz_selector.pack(pady=(0, 20))

        start_btn = ctk.CTkButton(
            self,
            text="Начать квиз",
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            width=440,
            height=50,
            corner_radius=12,
            fg_color=self.accent_color,
            hover_color=self.accent_hover,
            text_color="#121212",
            command=lambda: self.start_quiz(quizzes),
        )
        start_btn.pack(pady=(0, 12))

        create_quiz_button = ctk.CTkButton(
            self, text="+ Создать квиз",
            font=ctk.CTkFont(family="Segoe UI", size=14),
            width=440, height=44, corner_radius=12,
            fg_color=self.button_color, hover_color=self.button_hover,
            text_color=self.text_color,
            command=self.open_editor
        )
        create_quiz_button.pack()

    def start_quiz(self, quizzes):
        if not quizzes:
            messagebox.showwarning("Внимание", "Нет доступных квизов.")
            return

        selected = self.quiz_selector.get()
        if selected not in quizzes:
            messagebox.showwarning("Внимание", "Выберите квиз из списка.")
            return

        self.questions = self.get_questions_from(quizzes[selected])
        if not self.questions:
            return

        self.shuffled_questions = self.questions.copy()
        random.shuffle(self.shuffled_questions)
        self.current_question = 0
        self.score = 0
        self.show_question()

    def show_question(self):
        self.clear_window()
        self._answered = False

        q = self.shuffled_questions[self.current_question]
        options = q["options"].copy()
        random.shuffle(options)

        top_frame = ctk.CTkFrame(self, fg_color="transparent")
        top_frame.pack(fill="x", padx=40, pady=(30, 6))

        number_label = ctk.CTkLabel(
            top_frame,
            text=f"Вопрос {self.current_question + 1} из {len(self.shuffled_questions)}",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color=self.secondary_color
        )
        number_label.pack(side="left")

        self.time_label = ctk.CTkLabel(
            top_frame,
            text=f"⏱ {self.QUESTION_TIME} с",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            text_color=self.accent_color
        )
        self.time_label.pack(side="right")

        self.progress = ctk.CTkProgressBar(
            self,
            width=640,
            height=10,
            corner_radius=6,
            progress_color=self.accent_color,
            fg_color=self.button_color
        )
        self.progress.pack(pady=(0, 25))
        self.progress.set(1.0)

        question_label = ctk.CTkLabel(
            self,
            text=q["question"],
            font=ctk.CTkFont(family="Segoe UI", size=18, weight="bold"),
            text_color=self.text_color,
            wraplength=600,
            justify="center"
        )
        question_label.pack(pady=(0, 30))

        self.option_buttons = []
        for option in options:
            btn = ctk.CTkButton(
                self,
                text=option,
                font=ctk.CTkFont(family="Segoe UI", size=14),
                width=480,
                height=48,
                corner_radius=12,
                fg_color=self.button_color,
                hover_color=self.button_hover,
                text_color=self.text_color,
                command=lambda opt=option: self.check_answer(opt)
            )
            btn.pack(pady=6)
            self.option_buttons.append(btn)

        self._time_left = self.QUESTION_TIME
        self.tick()

    def tick(self):
        if self._answered:
            return

        self._time_left -= 0.1

        if self._time_left <= 0:
            self._time_left = 0
            self.progress.set(0)
            self.time_label.configure(text="⏱ 0 с", text_color=self.error_color)
            self.on_timeout()
            return

        fraction = self._time_left / self.QUESTION_TIME
        self.progress.set(fraction)

        if fraction > 0.5:
            color = self.accent_color
        elif fraction > 0.25:
            color = "#FFC107"
        else:
            color = self.error_color
        self.progress.configure(progress_color=color)

        self.time_label.configure(text=f"⏱ {int(self._time_left) + 1} с")

        self._timer_id = self.after(100, self.tick)

    def stop_timer(self):
        if self._timer_id is not None:
            try:
                self.after_cancel(self._timer_id)
            except Exception:
                pass
            self._timer_id = None

    def on_timeout(self):
        if self._answered:
            return
        self._answered = True
        self.stop_timer()

        correct = self.shuffled_questions[self.current_question]["answer"]
        for btn in self.option_buttons:
            btn.configure(state="disabled")
            if btn.cget("text") == correct:
                btn.configure(fg_color=self.success_color, hover_color=self.success_color)

        self.after(900, self.next_question)

    def check_answer(self, selected):
        if self._answered:
            return
        self._answered = True
        self.stop_timer()

        correct = self.shuffled_questions[self.current_question]["answer"]

        if selected == correct:
            self.score += 1

        for btn in self.option_buttons:
            btn.configure(state="disabled")
            text = btn.cget("text")
            if text == correct:
                btn.configure(fg_color=self.success_color, hover_color=self.success_color)
            elif text == selected and selected != correct:
                btn.configure(fg_color=self.error_color, hover_color=self.error_color)

        self.after(900, self.next_question)

    def next_question(self):
        self.current_question += 1
        if self.current_question < len(self.shuffled_questions):
            self.show_question()
        else:
            self.show_result()

    def show_result(self):
        self.clear_window()

        ctk.CTkLabel(
            self,
            text="Квиз завершён!",
            font=ctk.CTkFont(family="Segoe UI", size=26, weight="bold"),
            text_color=self.text_color,
        ).pack(pady=(100, 25))

        ctk.CTkLabel(
            self,
            text=f"{self.score} из {len(self.shuffled_questions)}",
            font=ctk.CTkFont(family="Segoe UI", size=36, weight="bold"),
            text_color=self.accent_color,
        ).pack(pady=(0, 8))

        percent = int((self.score / len(self.shuffled_questions)) * 100)
        ctk.CTkLabel(
            self,
            text=f"{percent}% правильных ответов",
            font=ctk.CTkFont(family="Segoe UI", size=14),
            text_color=self.secondary_color,
        ).pack(pady=(0, 50))

        ctk.CTkButton(
            self,
            text="Пройти ещё раз",
            font=ctk.CTkFont(family="Segoe UI", size=15),
            width=240,
            height=48,
            corner_radius=12,
            fg_color=self.accent_color,
            hover_color=self.accent_hover,
            text_color="#121212",
            command=lambda: self.start_quiz(self.get_list_quizzes()),
        ).pack(pady=(0, 14))

        ctk.CTkButton(
            self,
            text="К выбору квиза",
            font=ctk.CTkFont(family="Segoe UI", size=15),
            width=240,
            height=48,
            corner_radius=12,
            fg_color=self.button_color,
            hover_color=self.button_hover,
            text_color=self.text_color,
            command=self.show_start_screen,
        ).pack(pady=(0, 14))

        ctk.CTkButton(
            self,
            text="Выход",
            font=ctk.CTkFont(family="Segoe UI", size=15),
            width=240,
            height=48,
            corner_radius=12,
            fg_color=self.button_color,
            hover_color=self.button_hover,
            text_color=self.text_color,
            command=self.on_close,
        ).pack()
