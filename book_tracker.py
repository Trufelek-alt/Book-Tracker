#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Book Tracker — Трекер прочитанных книг с GUI, фильтрацией и сохранением в JSON
Автор: [Ваше Имя Фамилия]
"""

import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime

DATA_FILE = "books.json"
COMMON_GENRES = ["Художественная литература", "Научная фантастика", "Фэнтези", 
                 "Детектив", "Научпоп", "Биография", "Психология", "Бизнес", 
                 "Поэзия", "Учебная литература", "Другое"]


class BookTrackerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("📚 Book Tracker")
        self.root.geometry("850x620")
        self.root.resizable(False, False)
        
        self.books = []
        self.setup_ui()
        self.load_books()
    
    def setup_ui(self):
        """Создание и размещение всех элементов интерфейса"""
        
        # === Заголовок ===
        tk.Label(self.root, text="📚 Трекер прочитанных книг", 
                 font=("Segoe UI", 16, "bold")).pack(pady=10)
        
        # === Формы ввода ===
        form_frame = tk.LabelFrame(self.root, text="➕ Добавить новую книгу", padx=10, pady=10)
        form_frame.pack(fill="x", padx=10, pady=5)
        
        # Сетка 2x2 для полей
        tk.Label(form_frame, text="Название:").grid(row=0, column=0, sticky="e", pady=5)
        self.title_entry = tk.Entry(form_frame, width=35)
        self.title_entry.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(form_frame, text="Автор:").grid(row=1, column=0, sticky="e", pady=5)
        self.author_entry = tk.Entry(form_frame, width=35)
        self.author_entry.grid(row=1, column=1, padx=5, pady=5)
        
        tk.Label(form_frame, text="Жанр:").grid(row=2, column=0, sticky="e", pady=5)
        self.genre_combobox = ttk.Combobox(form_frame, width=33, values=COMMON_GENRES)
        self.genre_combobox.grid(row=2, column=1, padx=5, pady=5)
        self.genre_combobox.set(COMMON_GENRES[0])
        
        tk.Label(form_frame, text="Страниц:").grid(row=3, column=0, sticky="e", pady=5)
        self.pages_entry = tk.Entry(form_frame, width=15)
        self.pages_entry.grid(row=3, column=1, sticky="w", padx=5, pady=5)
        
        # Кнопка добавления
        tk.Button(form_frame, text="✅ Добавить книгу", command=self.add_book,
                  bg="#4CAF50", fg="white", font=("Segoe UI", 9, "bold"), width=20
                 ).grid(row=4, column=1, pady=10, sticky="e")
        
        # === Панель фильтрации ===
        filter_frame = tk.LabelFrame(self.root, text="🔍 Фильтрация", padx=10, pady=10)
        filter_frame.pack(fill="x", padx=10, pady=5)
        
        tk.Label(filter_frame, text="Жанр:").grid(row=0, column=0, sticky="e", padx=5)
        self.filter_genre_cb = ttk.Combobox(filter_frame, width=20, state="readonly")
        self.filter_genre_cb.grid(row=0, column=1, padx=5)
        self.filter_genre_cb.set("Все жанры")
        
        tk.Label(filter_frame, text="Мин. страниц:").grid(row=0, column=2, sticky="e", padx=5)
        self.filter_pages_entry = tk.Entry(filter_frame, width=8)
        self.filter_pages_entry.grid(row=0, column=3, padx=5)
        self.filter_pages_entry.insert(0, "200")
        
        tk.Button(filter_frame, text="Применить", command=self.apply_filters, width=12).grid(row=0, column=4, padx=5)
        tk.Button(filter_frame, text="Сбросить", command=self.reset_filters, width=12).grid(row=0, column=5, padx=5)
        
        # === Таблица книг ===
        table_frame = tk.Frame(self.root)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        columns = ("title", "author", "genre", "pages", "date")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)
        
        self.tree.heading("title", text="Название")
        self.tree.heading("author", text="Автор")
        self.tree.heading("genre", text="Жанр")
        self.tree.heading("pages", text="Страниц")
        self.tree.heading("date", text="Дата добавления")
        
        self.tree.column("title", width=250)
        self.tree.column("author", width=180)
        self.tree.column("genre", width=130)
        self.tree.column("pages", width=70, anchor="center")
        self.tree.column("date", width=110)
        
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # === Нижняя панель (Сохранение/Загрузка) ===
        bottom_frame = tk.Frame(self.root)
        bottom_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Button(bottom_frame, text="💾 Сохранить в JSON", command=self.save_books, width=20).pack(side="left", padx=5)
        tk.Button(bottom_frame, text="📥 Загрузить из JSON", command=self.load_books, width=20).pack(side="left", padx=5)
        tk.Button(bottom_frame, text="🗑️ Удалить выбранную", command=self.delete_selected, width=20, bg="#f44336", fg="white").pack(side="left", padx=5)
        
        # Статус-бар
        self.status_var = tk.StringVar(value="Готово к работе")
        tk.Label(bottom_frame, textvariable=self.status_var, font=("Segoe UI", 8), fg="gray").pack(side="right", padx=10)
    
    def validate_input(self):
        """Проверка корректности введённых данных"""
        title = self.title_entry.get().strip()
        author = self.author_entry.get().strip()
        genre = self.genre_combobox.get().strip()
        pages_str = self.pages_entry.get().strip()
        
        # Проверка на пустые поля
        if not title:
            messagebox.showwarning("Внимание", "Поле 'Название' не может быть пустым!")
            return None
        if not author:
            messagebox.showwarning("Внимание", "Поле 'Автор' не может быть пустым!")
            return None
        if not genre:
            messagebox.showwarning("Внимание", "Поле 'Жанр' не может быть пустым!")
            return None
            
        # Проверка количества страниц
        try:
            pages = int(pages_str)
            if pages <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка", "Количество страниц должно быть целым положительным числом!")
            return None
            
        return {"title": title, "author": author, "genre": genre, "pages": pages}
    
    def add_book(self):
        """Добавление книги в список и таблицу"""
        book_data = self.validate_input()
        if not book_data:
            return
            
        book_data["date_added"] = datetime.now().strftime("%Y-%m-%d %H:%M")
        self.books.append(book_data)
        
        self.refresh_table()
        self.update_filter_combobox()
        self.clear_form()
        self.status_var.set("✅ Книга успешно добавлена")
        self.save_books(auto=True)
    
    def clear_form(self):
        """Очистка полей ввода"""
        self.title_entry.delete(0, tk.END)
        self.author_entry.delete(0, tk.END)
        self.pages_entry.delete(0, tk.END)
        self.genre_combobox.set(COMMON_GENRES[0])
    
    def apply_filters(self):
        """Применение фильтров к таблице"""
        self.refresh_table()  # Сброс и полная перерисовка с учётом фильтров
    
    def reset_filters(self):
        """Сброс фильтров к значениям по умолчанию"""
        self.filter_genre_cb.set("Все жанры")
        self.filter_pages_entry.delete(0, tk.END)
        self.filter_pages_entry.insert(0, "200")
        self.refresh_table()
    
    def refresh_table(self):
        """Обновление отображения таблицы с учётом фильтров"""
        # Очистка текущего view
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        genre_filter = self.filter_genre_cb.get()
        try:
            min_pages = int(self.filter_pages_entry.get())
        except ValueError:
            min_pages = 0
            
        for book in self.books:
            # Логика фильтрации
            match_genre = (genre_filter == "Все жанры" or book["genre"] == genre_filter)
            match_pages = book["pages"] >= min_pages
            
            if match_genre and match_pages:
                self.tree.insert("", "end", values=(
                    book["title"],
                    book["author"],
                    book["genre"],
                    book["pages"],
                    book["date_added"]
                ))
                
        count = len([i for i in self.tree.get_children()])
        self.status_var.set(f"Отображено: {count} из {len(self.books)} книг")
    
    def update_filter_combobox(self):
        """Динамическое обновление списка жанров в фильтре"""
        unique_genres = sorted(set(book["genre"] for book in self.books))
        self.filter_genre_cb["values"] = ["Все жанры"] + unique_genres
    
    def save_books(self, auto=False):
        """Сохранение списка книг в JSON-файл"""
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(self.books, f, ensure_ascii=False, indent=2)
            if not auto:
                messagebox.showinfo("Успех", "Данные сохранены в books.json")
            self.status_var.set("💾 Сохранено")
        except Exception as e:
            messagebox.showerror("Ошибка сохранения", str(e))
    
    def load_books(self):
        """Загрузка списка книг из JSON-файла"""
        if not os.path.exists(DATA_FILE):
            messagebox.showinfo("Информация", "Файл books.json не найден. Начните с добавления книг.")
            return
            
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                self.books = json.load(f)
            self.refresh_table()
            self.update_filter_combobox()
            self.status_var.set("📥 Данные загружены")
            if not hasattr(self, '_loaded_once'):
                messagebox.showinfo("Успех", "История книг успешно загружена!")
                self._loaded_once = True
        except json.JSONDecodeError:
            messagebox.showerror("Ошибка", "Файл повреждён или имеет неверный формат JSON")
        except Exception as e:
            messagebox.showerror("Ошибка загрузки", str(e))
            
    def delete_selected(self):
        """Удаление выбранной строки из таблицы и списка"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите книгу для удаления!")
            return
            
        item = self.tree.item(selected[0])
        title = item["values"][0]
        author = item["values"][1]
        
        if messagebox.askyesno("Подтверждение", f"Удалить книгу '{title}' ({author})?"):
            # Удаляем из основного списка (по совпадению)
            for i, book in enumerate(self.books):
                if book["title"] == title and book["author"] == author:
                    del self.books[i]
                    break
                    
            self.refresh_table()
            self.update_filter_combobox()
            self.status_var.set("🗑️ Книга удалена")
            self.save_books(auto=True)


def main():
    root = tk.Tk()
    app = BookTrackerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()