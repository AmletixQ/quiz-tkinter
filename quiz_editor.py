import customtkinter as ctk
import json
import random
import os
import re
from tkinter import messagebox, simpledialog

ctk.set_appearance_mode("dark")


class QuizEditor(ctk.CTkToplevel):
    def __init__(self, master, on_saved=None):
        super().__init__(master)
        self.title("Создание квиза")
        self.geometry("760x740")
        self.resizable(False, False)

        self.on_saved = on_saved
        self.questions = []
        self.bg_color = master.bg_color
        self.text_color = master.text_color
        self.secondary_color = master.secondary_color
        self.button_color = master.button_color
        self.button_hover = master.button_hover
        self.accent_color = master.accent_color
        self.accent_hover = master.accent_hover
        self.error_color = master.error_color
        self.success_color = master.success_color

        self.configure(fg_color=self.bg_color)
        self.transient(master)
        self.grab_set()

        self.build_ui()

    def build_ui(self):
        name_frame = ctk.CTkFrame(self, fg_color="transparent")
        name_frame.pack(fill="x", padx=30, pady=(20, 10))

        quiz_title = ctk.CTkLabel(
            name_frame,
            text="Название квиза:",
            font=ctk.CTkFont(family="Segoe UI", size=14),
            text_color=self.text_color,
        )
        quiz_title.pack(side="left", padx=(0, 10))

        self.name_entry = ctk.CTkEntry(
            name_frame,
            width=250,
            height=36,
            corner_radius=10,
            fg_color=self.button_color,
            text_color=self.text_color,
            border_color=self.button_hover,
            font=ctk.CTkFont(family="Segoe UI", size=14),
        )
        self.name_entry.pack(side="left")

        quiz_filename = ctk.CTkLabel(
            name_frame,
            text="Файл:",
            font=ctk.CTkFont(family="Segoe UI", size=14),
            text_color=self.text_color,
        )
        quiz_filename.pack(side="left", padx=(4, 10))

        self.filename_entry = ctk.CTkEntry(
            name_frame,
            width=200, height=36, corner_radius=10,
            fg_color=self.button_color,
            text_color=self.text_color,
            border_color=self.button_hover,
            font=ctk.CTkFont(family="Segoe UI", size=14),
        )
        self.filename_entry.pack(side="left")

        form = ctk.CTkFrame(self, fg_color=self.button_color, corner_radius=12)
        form.pack(fill="x", padx=30, pady=(10, 10))

        inner = ctk.CTkFrame(form, fg_color="transparent")
        inner.pack(fill="x", padx=18, pady=18)

        ctk.CTkLabel(
            inner,
            text="Вопрос:",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color=self.secondary_color,
        ).grid(row=0, column=0, sticky="w", pady=(0, 4))

        self.q_entry = ctk.CTkEntry(
            inner,
            width=660,
            height=36,
            corner_radius=8,
            fg_color=self.bg_color,
            text_color=self.text_color,
            placeholder_text="Введите текст вопроса",
            font=ctk.CTkFont(family="Segoe UI", size=14),
        )
        self.q_entry.grid(row=1, column=0, columnspan=2, sticky="we", pady=(0, 12))

        self.var_entries = []
        self.correct_var = ctk.StringVar(value="0")

        for i in range(4):
            ctk.CTkRadioButton(
                inner,
                text="",
                variable=self.correct_var,
                value=str(i),
                width=24,
                fg_color=self.accent_color,
                hover_color=self.accent_hover,
                radiobutton_width=18,
                radiobutton_height=18,
            ).grid(row=2 + i, column=0, sticky="w", pady=4)

            entry = ctk.CTkEntry(
                inner,
                width=600,
                height=34,
                corner_radius=8,
                fg_color=self.bg_color,
                text_color=self.text_color,
                placeholder_text=f"Вариант {i + 1}",
                font=ctk.CTkFont(family="Segoe UI", size=14),
            )
            entry.grid(row=2 + i, column=1, sticky="we", pady=4)
            self.var_entries.append(entry)

        ctk.CTkLabel(
            inner,
            text="✓",
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            text_color=self.accent_color,
        ).grid(row=1, column=0, sticky="e", padx=(0, 4))

        inner.grid_columnconfigure(1, weight=1)

        add_btn = ctk.CTkButton(
            inner,
            text="+ Добавить вопрос",
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            height=40,
            corner_radius=10,
            fg_color=self.accent_color,
            hover_color=self.accent_hover,
            text_color="#121212",
            command=self.add_question,
        )
        add_btn.grid(row=6, column=0, columnspan=2, sticky="we", pady=(14, 0))

        added_labels = ctk.CTkLabel(
            self,
            text="Добавленные вопросы:",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color=self.secondary_color,
        )
        added_labels.pack(anchor="w", padx=30, pady=(6, 4))

        self.list_frame = ctk.CTkScrollableFrame(
            self, width=700, height=80, corner_radius=10, fg_color=self.button_color
        )
        self.list_frame.pack(fill="x", padx=30, pady=(0, 10))

        self.empty_label = ctk.CTkLabel(
            self.list_frame,
            text="Пока нет вопросов",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color=self.secondary_color,
        )
        self.empty_label.pack(pady=20)

        bottom = ctk.CTkFrame(self, fg_color="transparent")
        bottom.pack(fill="x", padx=30, pady=(0, 20))

        cancel_btn = ctk.CTkButton(
            bottom,
            text="Отмена",
            font=ctk.CTkFont(family="Segoe UI", size=14),
            width=160,
            height=44,
            corner_radius=10,
            fg_color=self.button_color,
            hover_color=self.button_hover,
            text_color=self.text_color,
            command=self.destroy,
        )
        cancel_btn.pack(side="left")

        save_btn = ctk.CTkButton(
            bottom,
            text="Сохранить квиз",
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            width=220,
            height=44,
            corner_radius=10,
            fg_color=self.accent_color,
            hover_color=self.accent_hover,
            text_color="#121212",
            command=self.save_quiz,
        )
        save_btn.pack(side="right")

    def add_question(self):
        text = self.q_entry.get().strip()
        if not text:
            messagebox.showwarning("Внимание", "Введите текст вопроса.", parent=self)
            return

        options = [e.get().strip() for e in self.var_entries]
        if any(not o for o in options):
            messagebox.showwarning(
                "Внимание", "Заполните все 4 варианта ответа.", parent=self
            )
            return

        if len(set(options)) != 4:
            messagebox.showwarning(
                "Внимание", "Варианты ответов не должны совпадать.", parent=self
            )
            return

        idx = int(self.correct_var.get())
        q = {"question": text, "options": options, "answer": options[idx]}
        self.questions.append(q)

        self.q_entry.delete(0, "end")
        for e in self.var_entries:
            e.delete(0, "end")
        self.correct_var.set("0")

        self.refresh_list()

    def refresh_list(self):
        for w in self.list_frame.winfo_children():
            w.destroy()

        if not self.questions:
            self.empty_label = ctk.CTkLabel(
                self.list_frame,
                text="Пока нет вопросов",
                font=ctk.CTkFont(family="Segoe UI", size=13),
                text_color=self.secondary_color,
            )
            self.empty_label.pack(pady=20)
            return

        for i, q in enumerate(self.questions):
            row = ctk.CTkFrame(self.list_frame, fg_color=self.bg_color, corner_radius=8)
            row.pack(fill="x", pady=4, padx=4)

            text_lbl = ctk.CTkLabel(
                row,
                text=f"{i + 1}. {q['question']}",
                font=ctk.CTkFont(family="Segoe UI", size=13),
                text_color=self.text_color,
                anchor="w",
                justify="left",
                wraplength=560,
            )
            text_lbl.pack(side="left", padx=10, pady=8, fill="x", expand=True)

            del_btn = ctk.CTkButton(
                row,
                text="✕",
                width=32,
                height=32,
                corner_radius=8,
                fg_color=self.error_color,
                hover_color="#B71C1C",
                text_color="white",
                command=lambda idx=i: self.delete_question(idx),
            )
            del_btn.pack(side="right", padx=8)

    def delete_question(self, idx):
        del self.questions[idx]
        self.refresh_list()

    def save_quiz(self):
        name = self.name_entry.get().strip()
        filename = self.filename_entry.get().strip()

        if not name:
            messagebox.showwarning("Внимание", "Введите название квиза.", parent=self)
            return

        if not re.fullmatch(r"[А-Яа-яЁёA-Za-z0-9 _\-]{1,60}", name):
            messagebox.showwarning(
                "Внимание",
                "Название может содержать только буквы, цифры, пробел, дефис и подчёркивание.",
                parent=self
            )
            return

        if not filename:
            messagebox.showwarning("Внимание", "Введите название квиза.", parent=self)
            return

        if not re.fullmatch(r"[A-Za-z0-9_\-]{1,60}", filename):
            messagebox.showwarning(
                "Внимание",
                "Имя файла может содержать только латиницу, цифры, _ и -.",
                parent=self,
            )
            return

        if not self.questions:
            messagebox.showwarning("Внимание", "Добавьте хотя бы один вопрос.", parent=self)
            return

        os.makedirs("quizzes", exist_ok=True)
        path = os.path.join("quizzes", f"{filename}.json")

        if os.path.exists(path):
            if not messagebox.askyesno(
                "Файл существует",
                f"Квиз «{name}» уже есть. Перезаписать?",
                parent=self
            ):
                return

        payload = {
            "title": name,
            "questions": self.questions
        }

        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(payload, f, ensure_ascii=False, indent=2)
        except OSError as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить файл:\n{e}", parent=self)
            return

        messagebox.showinfo("Готово", f"Квиз сохранён: {path}", parent=self)

        if self.on_saved:
            self.on_saved()

        self.destroy()
