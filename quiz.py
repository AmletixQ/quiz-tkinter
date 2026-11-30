import customtkinter as ctk
import json
import random
from tkinter import messagebox

ctk.set_appearance_mode("dark")


class QuizApp(ctk.CTk):
    QUESTION_TIME = 15

    def __init__(self):
        super().__init__()

        self.title("Учебный Квиз")
        self.geometry("720x560")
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

        self.questions = self.load_questions()
        self.current_question = 0
        self.score = 0
        self.shuffled_questions = []

        self._timer_id = None
        self._time_left = 0
        self._answered = False

        self.protocol("WM_DELETE_WINDOW", self._on_close)

        self.show_start_screen()

    def load_questions(self):
        try:
            with open("questions.json", "r", encoding="utf-8") as f:
                return json.load(f)
        except FileNotFoundError:
            messagebox.showerror("Ошибка", "Файл questions.json не найден!")
            self.destroy()
            return []
        except (json.JSONDecodeError, UnicodeDecodeError):
            messagebox.showerror(
                "Ошибка",
                "Не удалось прочитать questions.json.\n"
                "Убедитесь, что файл сохранён в кодировке UTF-8."
            )
            self.destroy()
            return []

    def _on_close(self):
        self._stop_timer()
        self.destroy()

    def clear_window(self):
        self._stop_timer()
        for widget in self.winfo_children():
            widget.destroy()

    def show_start_screen(self):
        self.clear_window()

        title = ctk.CTkLabel(
            self,
            text="Добро пожаловать\nв Квиз!",
            font=ctk.CTkFont(family="Segoe UI", size=28, weight="bold"),
            text_color=self.text_color,
            justify="center"
        )
        title.pack(pady=(110, 15))

        subtitle = ctk.CTkLabel(
            self,
            text=f"У вас будет {self.QUESTION_TIME} секунд на каждый вопрос",
            font=ctk.CTkFont(family="Segoe UI", size=14),
            text_color=self.secondary_color
        )
        subtitle.pack(pady=(0, 50))

        start_btn = ctk.CTkButton(
            self,
            text="Начать квиз",
            font=ctk.CTkFont(family="Segoe UI", size=16),
            width=240,
            height=50,
            corner_radius=12,
            fg_color=self.accent_color,
            hover_color=self.accent_hover,
            text_color="#121212",
            command=self.start_quiz
        )
        start_btn.pack()

    def start_quiz(self):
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
        self._tick()

    def _tick(self):
        if self._answered:
            return

        self._time_left -= 0.1

        if self._time_left <= 0:
            self._time_left = 0
            self.progress.set(0)
            self.time_label.configure(text="⏱ 0 с", text_color=self.error_color)
            self._on_timeout()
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

        self._timer_id = self.after(100, self._tick)

    def _stop_timer(self):
        if self._timer_id is not None:
            try:
                self.after_cancel(self._timer_id)
            except Exception:
                pass
            self._timer_id = None

    def _on_timeout(self):
        if self._answered:
            return
        self._answered = True
        self._stop_timer()

        correct = self.shuffled_questions[self.current_question]["answer"]
        for btn in self.option_buttons:
            btn.configure(state="disabled")
            if btn.cget("text") == correct:
                btn.configure(fg_color=self.success_color, hover_color=self.success_color)

        self.after(900, self._next_question)

    def check_answer(self, selected):
        if self._answered:
            return
        self._answered = True
        self._stop_timer()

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

        self.after(900, self._next_question)

    def _next_question(self):
        self.current_question += 1
        if self.current_question < len(self.shuffled_questions):
            self.show_question()
        else:
            self.show_result()

    def show_result(self):
        self.clear_window()

        title = ctk.CTkLabel(
            self,
            text="Квиз завершён!",
            font=ctk.CTkFont(family="Segoe UI", size=26, weight="bold"),
            text_color=self.text_color
        )
        title.pack(pady=(100, 25))

        score_label = ctk.CTkLabel(
            self,
            text=f"{self.score} из {len(self.shuffled_questions)}",
            font=ctk.CTkFont(family="Segoe UI", size=36, weight="bold"),
            text_color=self.accent_color
        )
        score_label.pack(pady=(0, 8))

        percent = int((self.score / len(self.shuffled_questions)) * 100)
        percent_label = ctk.CTkLabel(
            self,
            text=f"{percent}% правильных ответов",
            font=ctk.CTkFont(family="Segoe UI", size=14),
            text_color=self.secondary_color
        )
        percent_label.pack(pady=(0, 50))

        restart_btn = ctk.CTkButton(
            self,
            text="Пройти ещё раз",
            font=ctk.CTkFont(family="Segoe UI", size=15),
            width=240,
            height=48,
            corner_radius=12,
            fg_color=self.accent_color,
            hover_color=self.accent_hover,
            text_color="#121212",
            command=self.start_quiz
        )
        restart_btn.pack(pady=(0, 14))

        exit_btn = ctk.CTkButton(
            self,
            text="Выход",
            font=ctk.CTkFont(family="Segoe UI", size=15),
            width=240,
            height=48,
            corner_radius=12,
            fg_color=self.button_color,
            hover_color=self.button_hover,
            text_color=self.text_color,
            command=self._on_close
        )
        exit_btn.pack()
