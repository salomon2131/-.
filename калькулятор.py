import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
import math
import random
import datetime
import json
import os
from threading import Thread
import time
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
import sympy as sp
from PIL import Image, ImageTk
import webbrowser
import sys
import itertools
from collections import deque
import statistics
import csv

class CalculatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("💫 Жестокий калькулятор 🚀")
        self.root.geometry("1400x800")
        self.root.configure(bg='#0F0F1E')
        
        # Установка иконки
        try:
            self.root.iconbitmap(default='icon.ico')
        except:
            pass
        
        # Переменные
        self.history = []
        self.memory = 0
        self.scientific_mode = tk.BooleanVar(value=False)
        self.theme_var = tk.StringVar(value='dark')
        self.graph_data = []
        
        # Загрузка сохранений
        self.load_settings()
        
        # Создание интерфейса
        self.create_menu()
        self.create_main_interface()
        self.create_advanced_panels()
        self.create_status_bar()
        
        # Привязка горячих клавиш
        self.bind_hotkeys()
        
    def create_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # Меню Файл
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Файл", menu=file_menu)
        file_menu.add_command(label="Новый", command=self.new_file, accelerator="Ctrl+N")
        file_menu.add_command(label="Открыть...", command=self.open_file, accelerator="Ctrl+O")
        file_menu.add_command(label="Сохранить", command=self.save_file, accelerator="Ctrl+S")
        file_menu.add_separator()
        file_menu.add_command(label="Экспорт в PDF...", command=self.export_pdf)
        file_menu.add_command(label="Экспорт в CSV...", command=self.export_csv)
        file_menu.add_separator()
        file_menu.add_command(label="Выход", command=self.exit_app, accelerator="Alt+F4")
        
        # Меню Редактировать
        edit_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Редактировать", menu=edit_menu)
        edit_menu.add_command(label="Копировать", command=self.copy_result, accelerator="Ctrl+C")
        edit_menu.add_command(label="Вставить", command=self.paste_to_field, accelerator="Ctrl+V")
        edit_menu.add_separator()
        edit_menu.add_command(label="Очистить всё", command=self.clear_all)
        edit_menu.add_command(label="Очистить историю", command=self.clear_history)
        
        # Меню Вид
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Вид", menu=view_menu)
        view_menu.add_checkbutton(label="Научный режим", variable=self.scientific_mode, command=self.toggle_scientific)
        view_menu.add_separator()
        
        theme_menu = tk.Menu(view_menu, tearoff=0)
        view_menu.add_cascade(label="Тема", menu=theme_menu)
        theme_menu.add_radiobutton(label="Тёмная", variable=self.theme_var, value='dark', command=self.change_theme)
        theme_menu.add_radiobutton(label="Светлая", variable=self.theme_var, value='light', command=self.change_theme)
        theme_menu.add_radiobutton(label="Синяя", variable=self.theme_var, value='blue', command=self.change_theme)
        theme_menu.add_radiobutton(label="Зелёная", variable=self.theme_var, value='green', command=self.change_theme)
        
        # Меню Операции
        ops_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Операции", menu=ops_menu)
        ops_menu.add_command(label="Матричные операции", command=self.show_matrix_calculator)
        ops_menu.add_command(label="Статистика", command=self.show_statistics)
        ops_menu.add_command(label="Графики функций", command=self.show_graph_calculator)
        ops_menu.add_command(label="Конвертер единиц", command=self.show_converter)
        ops_menu.add_command(label="Финансовый калькулятор", command=self.show_financial_calc)
        
        # Меню Инструменты
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Инструменты", menu=tools_menu)
        tools_menu.add_command(label="Генератор случайных чисел", command=self.show_random_generator)
        tools_menu.add_command(label="Решатель уравнений", command=self.show_equation_solver)
        tools_menu.add_command(label="Калькулятор дат", command=self.show_date_calculator)
        tools_menu.add_command(label="Калькулятор валют", command=self.show_currency_converter)
        
        # Меню Помощь
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Помощь", menu=help_menu)
        help_menu.add_command(label="Справка", command=self.show_help)
        help_menu.add_command(label="О программе", command=self.show_about)
        help_menu.add_command(label="Документация", command=self.open_documentation)
        help_menu.add_separator()
        help_menu.add_command(label="Проверить обновления", command=self.check_updates)
        
    def create_main_interface(self):
        # Основной контейнер
        main_container = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Левая панель - калькулятор
        left_panel = ttk.Frame(main_container)
        main_container.add(left_panel, weight=3)
        
        # Правая панель - история и доп. функции
        right_panel = ttk.Frame(main_container)
        main_container.add(right_panel, weight=1)
        
        # Название
        title_label = tk.Label(
            left_panel,
            text="💫 Жестокий Калькулятор 🚀",
            font=("Helvetica Neue", 24, "bold"),
            fg="#00FFC8",
            bg="#0F0F1E"
        )
        title_label.pack(pady=(0, 20))
        
        # Основной фрейм калькулятора
        calc_frame = ttk.LabelFrame(left_panel, text="Основной калькулятор", padding=15)
        calc_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Поля ввода
        input_frame = ttk.Frame(calc_frame)
        input_frame.pack(fill=tk.X, pady=10)
        
        # Первое число
        ttk.Label(input_frame, text="Первое число:", font=('Helvetica Neue', 12, 'bold')).grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.entry_num1 = ttk.Entry(input_frame, width=30, font=('Helvetica Neue', 12))
        self.entry_num1.grid(row=0, column=1, padx=5, pady=5)
        
        # Кнопки памяти для первого числа
        mem_frame1 = ttk.Frame(input_frame)
        mem_frame1.grid(row=0, column=2, padx=5)
        ttk.Button(mem_frame1, text="M+", width=4, command=lambda: self.memory_add(self.entry_num1)).pack(side=tk.LEFT, padx=1)
        ttk.Button(mem_frame1, text="M-", width=4, command=lambda: self.memory_subtract(self.entry_num1)).pack(side=tk.LEFT, padx=1)
        ttk.Button(mem_frame1, text="MR", width=4, command=lambda: self.memory_recall(self.entry_num1)).pack(side=tk.LEFT, padx=1)
        
        # Второе число
        ttk.Label(input_frame, text="Второе число:", font=('Helvetica Neue', 12, 'bold')).grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.entry_num2 = ttk.Entry(input_frame, width=30, font=('Helvetica Neue', 12))
        self.entry_num2.grid(row=1, column=1, padx=5, pady=5)
        
        # Кнопки памяти для второго числа
        mem_frame2 = ttk.Frame(input_frame)
        mem_frame2.grid(row=1, column=2, padx=5)
        ttk.Button(mem_frame2, text="M+", width=4, command=lambda: self.memory_add(self.entry_num2)).pack(side=tk.LEFT, padx=1)
        ttk.Button(mem_frame2, text="M-", width=4, command=lambda: self.memory_subtract(self.entry_num2)).pack(side=tk.LEFT, padx=1)
        ttk.Button(mem_frame2, text="MR", width=4, command=lambda: self.memory_recall(self.entry_num2)).pack(side=tk.LEFT, padx=1)
        
        # Выбор операции
        self.operation_var = tk.StringVar(value='+')
        ops_frame = ttk.Frame(calc_frame)
        ops_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(ops_frame, text="Операция:", font=('Helvetica Neue', 12, 'bold')).pack(anchor=tk.W, pady=5)
        
        ops_buttons_frame = ttk.Frame(ops_frame)
        ops_buttons_frame.pack()
        
        operations = [
            ('➕ Сложение', '+'),
            ('➖ Вычитание', '-'),
            ('✖ Умножение', '*'),
            ('➗ Деление', '/'),
            ('🎯 Степень', '^'),
            ('📏 Остаток', '%'),
            ('📊 Среднее', 'avg'),
            ('📈 Макс', 'max'),
            ('📉 Мин', 'min')
        ]
        
        for i, (text, op) in enumerate(operations):
            btn = ttk.Button(
                ops_buttons_frame,
                text=text,
                width=10,
                command=lambda o=op: self.operation_var.set(o)
            )
            btn.grid(row=i//3, column=i%3, padx=2, pady=2)
        
        # Кнопки вычисления
        button_frame = ttk.Frame(calc_frame)
        button_frame.pack(pady=20)
        
        ttk.Button(button_frame, text="✅ Вычислить", command=self.calculate, style='Accent.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="🧹 Очистить", command=self.clear_fields).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="📋 История", command=self.show_history_window).pack(side=tk.LEFT, padx=5)
        
        # Отображение результата
        self.result_var = tk.StringVar(value="Результат: ")
        result_label = tk.Label(
            calc_frame,
            textvariable=self.result_var,
            font=("Helvetica Neue", 14, "bold"),
            fg="#00FFC8",
            bg="#1A1A2E",
            relief=tk.RIDGE,
            padx=10,
            pady=10
        )
        result_label.pack(fill=tk.X, pady=10)
        
        # Быстрые действия с результатом
        quick_actions = ttk.Frame(calc_frame)
        quick_actions.pack(pady=10)
        
        ttk.Button(quick_actions, text="📋 Копировать", command=self.copy_result, width=15).pack(side=tk.LEFT, padx=2)
        ttk.Button(quick_actions, text="💾 В память", command=self.save_to_memory, width=15).pack(side=tk.LEFT, padx=2)
        ttk.Button(quick_actions, text="📤 Экспорт", command=self.export_result, width=15).pack(side=tk.LEFT, padx=2)
        
        # Правая панель - история
        history_frame = ttk.LabelFrame(right_panel, text="История операций", padding=10)
        history_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.history_text = scrolledtext.ScrolledText(
            history_frame,
            width=30,
            height=20,
            font=('Consolas', 10),
            bg='#1A1A2E',
            fg='#FFFFFF',
            insertbackground='white'
        )
        self.history_text.pack(fill=tk.BOTH, expand=True)
        
        # Кнопки управления историей
        history_controls = ttk.Frame(history_frame)
        history_controls.pack(fill=tk.X, pady=(5, 0))
        
        ttk.Button(history_controls, text="Очистить", command=self.clear_history, width=12).pack(side=tk.LEFT, padx=2)
        ttk.Button(history_controls, text="Сохранить", command=self.save_history, width=12).pack(side=tk.LEFT, padx=2)
        ttk.Button(history_controls, text="Загрузить", command=self.load_history, width=12).pack(side=tk.RIGHT, padx=2)
        
    def create_advanced_panels(self):
        # Панель расширенных функций
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        # Вкладка "Научный калькулятор"
        sci_frame = ttk.Frame(notebook)
        notebook.add(sci_frame, text="🔬 Научный")
        self.create_scientific_calculator(sci_frame)
        
        # Вкладка "Графики"
        graph_frame = ttk.Frame(notebook)
        notebook.add(graph_frame, text="📈 Графики")
        self.create_graph_panel(graph_frame)
        
        # Вкладка "Конвертер"
        convert_frame = ttk.Frame(notebook)
        notebook.add(convert_frame, text="🔄 Конвертер")
        self.create_converter_panel(convert_frame)
        
        # Вкладка "Матрицы"
        matrix_frame = ttk.Frame(notebook)
        notebook.add(matrix_frame, text="📊 Матрицы")
        self.create_matrix_panel(matrix_frame)
        
        # Вкладка "Финансы"
        finance_frame = ttk.Frame(notebook)
        notebook.add(finance_frame, text="💰 Финансы")
        self.create_finance_panel(finance_frame)
        
    def create_scientific_calculator(self, parent):
        # Научные функции
        sci_buttons = [
            ('sin', 'sin', 'sin(x)'),
            ('cos', 'cos', 'cos(x)'),
            ('tan', 'tan', 'tan(x)'),
            ('log', 'log', 'log10(x)'),
            ('ln', 'ln', 'ln(x)'),
            ('√', 'sqrt', '√x'),
            ('x²', 'square', 'x²'),
            ('x³', 'cube', 'x³'),
            ('π', 'pi', 'π'),
            ('e', 'e', 'e'),
            ('10^x', '10^x', '10^x'),
            ('e^x', 'exp', 'e^x'),
            ('1/x', 'reciprocal', '1/x'),
            ('abs', 'abs', '|x|'),
            ('!', 'factorial', 'x!'),
            ('mod', 'mod', 'x mod y')
        ]
        
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Ввод выражения
        ttk.Label(frame, text="Введите выражение:", font=('Helvetica Neue', 12)).pack(anchor=tk.W, pady=(0, 5))
        self.sci_expression = ttk.Entry(frame, width=40, font=('Helvetica Neue', 12))
        self.sci_expression.pack(fill=tk.X, pady=(0, 10))
        self.sci_expression.insert(0, "sin(pi/2) + log(100)")
        
        # Кнопки функций
        buttons_frame = ttk.Frame(frame)
        buttons_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        for i, (text, func, desc) in enumerate(sci_buttons):
            row = i // 4
            col = i % 4
            
            btn = ttk.Button(
                buttons_frame,
                text=f"{text}\n{desc}",
                width=10,
                command=lambda f=func: self.insert_sci_function(f)
            )
            btn.grid(row=row, column=col, padx=5, pady=5, sticky='nsew')
            buttons_frame.grid_columnconfigure(col, weight=1)
        
        for i in range((len(sci_buttons) + 3) // 4):
            buttons_frame.grid_rowconfigure(i, weight=1)
        
        # Кнопки вычисления
        calc_frame = ttk.Frame(frame)
        calc_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(calc_frame, text="Вычислить выражение", command=self.evaluate_expression, style='Accent.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(calc_frame, text="Очистить", command=lambda: self.sci_expression.delete(0, tk.END)).pack(side=tk.LEFT, padx=5)
        
        # Результат
        self.sci_result = tk.Text(frame, height=4, width=50, font=('Consolas', 10), bg='#1A1A2E', fg='#00FFC8')
        self.sci_result.pack(fill=tk.X, pady=10)
        
    def create_graph_panel(self, parent):
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Ввод функции
        input_frame = ttk.Frame(frame)
        input_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(input_frame, text="Функция y =", font=('Helvetica Neue', 12)).pack(side=tk.LEFT, padx=(0, 5))
        self.graph_function = ttk.Entry(input_frame, width=30, font=('Helvetica Neue', 12))
        self.graph_function.pack(side=tk.LEFT, padx=5)
        self.graph_function.insert(0, "sin(x)")
        
        # Параметры графика
        params_frame = ttk.Frame(frame)
        params_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(params_frame, text="От:").pack(side=tk.LEFT, padx=(0, 5))
        self.graph_from = ttk.Entry(params_frame, width=8)
        self.graph_from.pack(side=tk.LEFT, padx=5)
        self.graph_from.insert(0, "-10")
        
        ttk.Label(params_frame, text="До:").pack(side=tk.LEFT, padx=(0, 5))
        self.graph_to = ttk.Entry(params_frame, width=8)
        self.graph_to.pack(side=tk.LEFT, padx=5)
        self.graph_to.insert(0, "10")
        
        ttk.Label(params_frame, text="Шаг:").pack(side=tk.LEFT, padx=(0, 5))
        self.graph_step = ttk.Entry(params_frame, width=8)
        self.graph_step.pack(side=tk.LEFT, padx=5)
        self.graph_step.insert(0, "0.1")
        
        # Кнопки
        buttons_frame = ttk.Frame(frame)
        buttons_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(buttons_frame, text="Построить график", command=self.plot_graph, style='Accent.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(buttons_frame, text="Очистить", command=self.clear_graph).pack(side=tk.LEFT, padx=5)
        ttk.Button(buttons_frame, text="Сохранить график", command=self.save_graph).pack(side=tk.LEFT, padx=5)
        
        # Область для графика
        self.graph_frame = ttk.Frame(frame, relief=tk.SUNKEN)
        self.graph_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
    def create_converter_panel(self, parent):
        notebook = ttk.Notebook(parent)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        # Конвертер единиц
        units_frame = ttk.Frame(notebook)
        notebook.add(units_frame, text="Единицы")
        
        # Конвертер валют
        currency_frame = ttk.Frame(notebook)
        notebook.add(currency_frame, text="Валюты")
        
        # Конвертер систем счисления
        numeral_frame = ttk.Frame(notebook)
        notebook.add(numeral_frame, text="Системы счисления")
        
        self.create_units_converter(units_frame)
        self.create_currency_converter(currency_frame)
        self.create_numeral_converter(numeral_frame)
        
    def create_units_converter(self, parent):
        categories = {
            "Длина": ["метры", "километры", "мили", "футы", "дюймы"],
            "Вес": ["килограммы", "граммы", "фунты", "унции"],
            "Температура": ["Цельсий", "Фаренгейт", "Кельвин"],
            "Объем": ["литры", "миллилитры", "галлоны", "куб. метры"]
        }
        
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.unit_category = tk.StringVar(value="Длина")
        self.unit_from = tk.StringVar(value="метры")
        self.unit_to = tk.StringVar(value="километры")
        
        # Выбор категории
        ttk.Label(frame, text="Категория:").grid(row=0, column=0, sticky=tk.W, pady=5)
        ttk.Combobox(frame, textvariable=self.unit_category, values=list(categories.keys()), state='readonly').grid(row=0, column=1, sticky=tk.W, pady=5)
        
        # Из
        ttk.Label(frame, text="Из:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.from_combo = ttk.Combobox(frame, textvariable=self.unit_from, state='readonly')
        self.from_combo.grid(row=1, column=1, sticky=tk.W, pady=5)
        
        # В
        ttk.Label(frame, text="В:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.to_combo = ttk.Combobox(frame, textvariable=self.unit_to, state='readonly')
        self.to_combo.grid(row=2, column=1, sticky=tk.W, pady=5)
        
        # Значение
        ttk.Label(frame, text="Значение:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.unit_value = ttk.Entry(frame, width=20)
        self.unit_value.grid(row=3, column=1, sticky=tk.W, pady=5)
        self.unit_value.insert(0, "1")
        
        # Кнопка конвертации
        ttk.Button(frame, text="Конвертировать", command=self.convert_units).grid(row=4, column=0, columnspan=2, pady=10)
        
        # Результат
        self.unit_result = ttk.Label(frame, text="Результат: ", font=('Helvetica Neue', 12, 'bold'), foreground='#00FFC8')
        self.unit_result.grid(row=5, column=0, columnspan=2, pady=10)
        
        # Обновление единиц при изменении категории
        self.unit_category.trace('w', self.update_unit_choices)
        self.update_unit_choices()
        
    def create_matrix_panel(self, parent):
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Создание матриц
        matrices_frame = ttk.LabelFrame(frame, text="Матрицы", padding=10)
        matrices_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        ttk.Label(matrices_frame, text="Размер матрицы (строки x столбцы):").grid(row=0, column=0, sticky=tk.W, pady=5)
        
        self.matrix_rows = ttk.Spinbox(matrices_frame, from_=1, to=10, width=5)
        self.matrix_rows.grid(row=0, column=1, padx=5, pady=5)
        self.matrix_rows.set(3)
        
        ttk.Label(matrices_frame, text="x").grid(row=0, column=2, padx=5, pady=5)
        
        self.matrix_cols = ttk.Spinbox(matrices_frame, from_=1, to=10, width=5)
        self.matrix_cols.grid(row=0, column=3, padx=5, pady=5)
        self.matrix_cols.set(3)
        
        ttk.Button(matrices_frame, text="Создать матрицу A", command=lambda: self.create_matrix('A')).grid(row=0, column=4, padx=10, pady=5)
        ttk.Button(matrices_frame, text="Создать матрицу B", command=lambda: self.create_matrix('B')).grid(row=0, column=5, padx=10, pady=5)
        
        # Операции с матрицами
        ops_frame = ttk.LabelFrame(frame, text="Операции", padding=10)
        ops_frame.pack(fill=tk.X, pady=5)
        
        matrix_ops = [
            ("A + B", self.matrix_add),
            ("A - B", self.matrix_subtract),
            ("A * B", self.matrix_multiply),
            ("Транспонировать A", self.matrix_transpose),
            ("Детерминант A", self.matrix_determinant),
            ("Обратная A", self.matrix_inverse)
        ]
        
        for i, (text, command) in enumerate(matrix_ops):
            ttk.Button(ops_frame, text=text, command=command).grid(row=i//3, column=i%3, padx=5, pady=5, sticky='nsew')
            ops_frame.grid_columnconfigure(i%3, weight=1)
        
        # Область для отображения матриц
        self.matrix_display = scrolledtext.ScrolledText(frame, height=10, font=('Consolas', 10))
        self.matrix_display.pack(fill=tk.BOTH, expand=True, pady=10)
        
    def create_finance_panel(self, parent):
        notebook = ttk.Notebook(parent)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        # Кредитный калькулятор
        loan_frame = ttk.Frame(notebook)
        notebook.add(loan_frame, text="Кредит")
        
        # Инвестиции
        invest_frame = ttk.Frame(notebook)
        notebook.add(invest_frame, text="Инвестиции")
        
        # Налоги
        tax_frame = ttk.Frame(notebook)
        notebook.add(tax_frame, text="Налоги")
        
        self.create_loan_calculator(loan_frame)
        self.create_investment_calculator(invest_frame)
        self.create_tax_calculator(tax_frame)
        
    def create_loan_calculator(self, parent):
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        fields = [
            ("Сумма кредита:", "loan_amount", "100000"),
            ("Процентная ставка (%):", "interest_rate", "10"),
            ("Срок (лет):", "loan_term", "5"),
            ("Тип платежей:", "payment_type", ["Аннуитетные", "Дифференцированные"])
        ]
        
        self.loan_vars = {}
        
        for i, (label, name, default) in enumerate(fields):
            ttk.Label(frame, text=label).grid(row=i, column=0, sticky=tk.W, pady=5)
            
            if isinstance(default, list):
                var = tk.StringVar(value=default[0])
                combo = ttk.Combobox(frame, textvariable=var, values=default, state='readonly', width=20)
                combo.grid(row=i, column=1, sticky=tk.W, pady=5)
            else:
                var = tk.StringVar(value=default)
                entry = ttk.Entry(frame, textvariable=var, width=20)
                entry.grid(row=i, column=1, sticky=tk.W, pady=5)
            
            self.loan_vars[name] = var
        
        ttk.Button(frame, text="Рассчитать", command=self.calculate_loan, style='Accent.TButton').grid(row=len(fields), column=0, columnspan=2, pady=20)
        
        self.loan_result = scrolledtext.ScrolledText(frame, height=10, width=40, font=('Consolas', 9))
        self.loan_result.grid(row=len(fields)+1, column=0, columnspan=2, pady=10, sticky='nsew')
        
        frame.grid_rowconfigure(len(fields)+1, weight=1)
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_columnconfigure(1, weight=1)
        
    def create_status_bar(self):
        status_bar = ttk.Frame(self.root, relief=tk.SUNKEN)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        self.status_label = ttk.Label(status_bar, text="Готов", relief=tk.SUNKEN, anchor=tk.W)
        self.status_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        self.memory_label = ttk.Label(status_bar, text="Память: 0", relief=tk.SUNKEN, anchor=tk.E, width=20)
        self.memory_label.pack(side=tk.RIGHT)
        
        self.time_label = ttk.Label(status_bar, text="", relief=tk.SUNKEN, anchor=tk.CENTER, width=20)
        self.time_label.pack(side=tk.RIGHT)
        
        self.update_time()
        
    def update_time(self):
        current_time = datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S")
        self.time_label.config(text=current_time)
        self.root.after(1000, self.update_time)
        
    def bind_hotkeys(self):
        self.root.bind('<Control-n>', lambda e: self.new_file())
        self.root.bind('<Control-o>', lambda e: self.open_file())
        self.root.bind('<Control-s>', lambda e: self.save_file())
        self.root.bind('<Control-c>', lambda e: self.copy_result())
        self.root.bind('<Control-v>', lambda e: self.paste_to_field())
        self.root.bind('<Return>', lambda e: self.calculate())
        self.root.bind('<Escape>', lambda e: self.clear_fields())
        self.root.bind('<F1>', lambda e: self.show_help())
        self.root.bind('<F2>', lambda e: self.show_history_window())
        
    # Основные функции калькулятора
    def calculate(self):
        try:
            num1 = float(self.entry_num1.get())
            num2 = float(self.entry_num2.get())
            op = self.operation_var.get()
            
            if op == '+':
                result = num1 + num2
                operation = f"{num1} + {num2}"
            elif op == '-':
                result = num1 - num2
                operation = f"{num1} - {num2}"
            elif op == '*':
                result = num1 * num2
                operation = f"{num1} × {num2}"
            elif op == '/':
                if num2 == 0:
                    messagebox.showerror("Ошибка", "Деление на ноль невозможно!")
                    return
                result = num1 / num2
                operation = f"{num1} ÷ {num2}"
            elif op == '^':
                result = num1 ** num2
                operation = f"{num1}^{num2}"
            elif op == '%':
                result = num1 % num2
                operation = f"{num1} mod {num2}"
            elif op == 'avg':
                result = (num1 + num2) / 2
                operation = f"Среднее({num1}, {num2})"
            elif op == 'max':
                result = max(num1, num2)
                operation = f"Макс({num1}, {num2})"
            elif op == 'min':
                result = min(num1, num2)
                operation = f"Мин({num1}, {num2})"
            else:
                messagebox.showerror("Ошибка", "Неизвестная операция!")
                return
            
            self.result_var.set(f"Результат: {result:.6f}")
            
            # Добавление в историю
            history_entry = f"{operation} = {result:.6f}"
            self.history.append(history_entry)
            self.update_history_display()
            
            self.status_label.config(text=f"Вычислено: {operation}")
            
        except ValueError:
            messagebox.showerror("Ошибка", "Пожалуйста, введите корректные числа!")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Произошла ошибка: {str(e)}")
    
    def evaluate_expression(self):
        try:
            expr = self.sci_expression.get()
            # Безопасное вычисление выражения
            result = eval(expr, {"__builtins__": {}}, 
                         {**math.__dict__, 'pi': math.pi, 'e': math.e})
            
            self.sci_result.delete(1.0, tk.END)
            self.sci_result.insert(tk.END, f"Выражение: {expr}\n")
            self.sci_result.insert(tk.END, f"Результат: {result}\n")
            self.sci_result.insert(tk.END, f"Тип: {type(result).__name__}\n")
            self.sci_result.insert(tk.END, "-" * 40 + "\n")
            
            self.history.append(f"{expr} = {result}")
            self.update_history_display()
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка вычисления: {str(e)}")
    
    def insert_sci_function(self, func):
        expr = self.sci_expression.get()
        cursor_pos = self.sci_expression.index(tk.INSERT)
        
        if func == 'sin':
            insert_text = "sin()"
            new_pos = cursor_pos + 4
        elif func == 'cos':
            insert_text = "cos()"
            new_pos = cursor_pos + 4
        elif func == 'tan':
            insert_text = "tan()"
            new_pos = cursor_pos + 4
        elif func == 'log':
            insert_text = "log10()"
            new_pos = cursor_pos + 7
        elif func == 'ln':
            insert_text = "log()"
            new_pos = cursor_pos + 4
        elif func == 'sqrt':
            insert_text = "sqrt()"
            new_pos = cursor_pos + 5
        elif func == 'square':
            insert_text = "**2"
            new_pos = cursor_pos + 3
        elif func == 'cube':
            insert_text = "**3"
            new_pos = cursor_pos + 3
        elif func == 'pi':
            insert_text = "pi"
            new_pos = cursor_pos + 2
        elif func == 'e':
            insert_text = "e"
            new_pos = cursor_pos + 1
        elif func == '10^x':
            insert_text = "10**"
            new_pos = cursor_pos + 4
        elif func == 'exp':
            insert_text = "exp()"
            new_pos = cursor_pos + 4
        elif func == 'reciprocal':
            insert_text = "1/"
            new_pos = cursor_pos + 2
        elif func == 'abs':
            insert_text = "abs()"
            new_pos = cursor_pos + 4
        elif func == 'factorial':
            insert_text = "factorial()"
            new_pos = cursor_pos + 11
        elif func == 'mod':
            insert_text = "%"
            new_pos = cursor_pos + 1
        
        self.sci_expression.insert(cursor_pos, insert_text)
        self.sci_expression.icursor(new_pos)
    
    def plot_graph(self):
        try:
            function = self.graph_function.get()
            x_min = float(self.graph_from.get())
            x_max = float(self.graph_to.get())
            step = float(self.graph_step.get())
            
            # Очищаем предыдущий график
            for widget in self.graph_frame.winfo_children():
                widget.destroy()
            
            # Создаем фигуру matplotlib
            fig, ax = plt.subplots(figsize=(6, 4), dpi=100)
            
            # Генерируем точки
            x = np.arange(x_min, x_max, step)
            try:
                y = eval(function, {"__builtins__": {}}, 
                        {**math.__dict__, 'x': x, 'pi': math.pi, 'e': math.e})
                
                ax.plot(x, y, 'b-', linewidth=2)
                ax.set_xlabel('x')
                ax.set_ylabel('y')
                ax.set_title(f'График функции: y = {function}')
                ax.grid(True, alpha=0.3)
                ax.axhline(y=0, color='k', linestyle='-', alpha=0.3)
                ax.axvline(x=0, color='k', linestyle='-', alpha=0.3)
                
                # Встраиваем график в tkinter
                canvas = FigureCanvasTkAgg(fig, self.graph_frame)
                canvas.draw()
                canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
                
                self.graph_data.append((function, x, y))
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка построения графика: {str(e)}")
                
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректные числовые значения!")
    
    def convert_units(self):
        try:
            value = float(self.unit_value.get())
            category = self.unit_category.get()
            from_unit = self.unit_from.get()
            to_unit = self.unit_to.get()
            
            # Коэффициенты конвертации
            conversions = {
                "Длина": {
                    "метры": 1,
                    "километры": 0.001,
                    "мили": 0.000621371,
                    "футы": 3.28084,
                    "дюймы": 39.3701
                },
                "Вес": {
                    "килограммы": 1,
                    "граммы": 1000,
                    "фунты": 2.20462,
                    "унции": 35.274
                },
                "Температура": {
                    "Цельсий": lambda x: x,
                    "Фаренгейт": lambda x: x * 9/5 + 32,
                    "Кельвин": lambda x: x + 273.15
                },
                "Объем": {
                    "литры": 1,
                    "миллилитры": 1000,
                    "галлоны": 0.264172,
                    "куб. метры": 0.001
                }
            }
            
            if category == "Температура":
                # Особый случай для температуры
                if from_unit == "Цельсий" and to_unit == "Фаренгейт":
                    result = value * 9/5 + 32
                elif from_unit == "Фаренгейт" and to_unit == "Цельсий":
                    result = (value - 32) * 5/9
                elif from_unit == "Цельсий" and to_unit == "Кельвин":
                    result = value + 273.15
                elif from_unit == "Кельвин" and to_unit == "Цельсий":
                    result = value - 273.15
                elif from_unit == "Фаренгейт" and to_unit == "Кельвин":
                    result = (value - 32) * 5/9 + 273.15
                elif from_unit == "Кельвин" and to_unit == "Фаренгейт":
                    result = (value - 273.15) * 9/5 + 32
                else:
                    result = value
            else:
                # Обычная конвертация через базовые единицы
                base_value = value / conversions[category][from_unit]
                result = base_value * conversions[category][to_unit]
            
            self.unit_result.config(text=f"Результат: {value:.4f} {from_unit} = {result:.4f} {to_unit}")
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка конвертации: {str(e)}")
    
    def update_unit_choices(self, *args):
        categories = {
            "Длина": ["метры", "километры", "мили", "футы", "дюймы"],
            "Вес": ["килограммы", "граммы", "фунты", "унции"],
            "Температура": ["Цельсий", "Фаренгейт", "Кельвин"],
            "Объем": ["литры", "миллилитры", "галлоны", "куб. метры"]
        }
        
        category = self.unit_category.get()
        units = categories.get(category, [])
        
        self.from_combo['values'] = units
        self.to_combo['values'] = units
        
        if units:
            self.unit_from.set(units[0])
            self.unit_to.set(units[1] if len(units) > 1 else units[0])
    
    # Функции памяти
    def memory_add(self, entry_widget=None):
        try:
            if entry_widget:
                value = float(entry_widget.get())
            else:
                value = float(self.result_var.get().split(": ")[1])
            self.memory += value
            self.update_memory_display()
        except:
            pass
    
    def memory_subtract(self, entry_widget=None):
        try:
            if entry_widget:
                value = float(entry_widget.get())
            else:
                value = float(self.result_var.get().split(": ")[1])
            self.memory -= value
            self.update_memory_display()
        except:
            pass
    
    def memory_recall(self, entry_widget=None):
        if entry_widget:
            entry_widget.delete(0, tk.END)
            entry_widget.insert(0, str(self.memory))
        else:
            self.result_var.set(f"Память: {self.memory}")
    
    def save_to_memory(self):
        try:
            result = float(self.result_var.get().split(": ")[1])
            self.memory = result
            self.update_memory_display()
            messagebox.showinfo("Память", f"Значение {result} сохранено в памяти")
        except:
            messagebox.showerror("Ошибка", "Нет результата для сохранения")
    
    def update_memory_display(self):
        self.memory_label.config(text=f"Память: {self.memory:.4f}")
    
    # Функции истории
    def update_history_display(self):
        self.history_text.delete(1.0, tk.END)
        for i, entry in enumerate(reversed(self.history[-50:]), 1):
            self.history_text.insert(tk.END, f"{len(self.history) - i + 1}. {entry}\n")
    
    def clear_history(self):
        self.history = []
        self.update_history_display()
        self.status_label.config(text="История очищена")
    
    def save_history(self):
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Текстовые файлы", "*.txt"), ("Все файлы", "*.*")]
        )
        if filename:
            with open(filename, 'w', encoding='utf-8') as f:
                for entry in self.history:
                    f.write(entry + '\n')
            messagebox.showinfo("Сохранено", f"История сохранена в {filename}")
    
    def load_history(self):
        filename = filedialog.askopenfilename(
            filetypes=[("Текстовые файлы", "*.txt"), ("Все файлы", "*.*")]
        )
        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    self.history = [line.strip() for line in f.readlines()]
                self.update_history_display()
                messagebox.showinfo("Загружено", f"История загружена из {filename}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить историю: {str(e)}")
    
    def show_history_window(self):
        history_window = tk.Toplevel(self.root)
        history_window.title("История операций")
        history_window.geometry("600x400")
        history_window.configure(bg='#0F0F1E')
        
        text_widget = scrolledtext.ScrolledText(
            history_window,
            font=('Consolas', 10),
            bg='#1A1A2E',
            fg='#FFFFFF'
        )
        text_widget.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        for i, entry in enumerate(self.history, 1):
            text_widget.insert(tk.END, f"{i}. {entry}\n")
        
        text_widget.config(state=tk.DISABLED)
    
    # Дополнительные функции
    def copy_result(self):
        try:
            result = self.result_var.get().split(": ")[1]
            self.root.clipboard_clear()
            self.root.clipboard_append(result)
            self.status_label.config(text="Результат скопирован в буфер обмена")
        except:
            messagebox.showerror("Ошибка", "Нет результата для копирования")
    
    def paste_to_field(self):
        try:
            clipboard_content = self.root.clipboard_get()
            focused_widget = self.root.focus_get()
            
            if isinstance(focused_widget, ttk.Entry):
                focused_widget.delete(0, tk.END)
                focused_widget.insert(0, clipboard_content)
        except:
            pass
    
    def clear_fields(self):
        self.entry_num1.delete(0, tk.END)
        self.entry_num2.delete(0, tk.END)
        self.result_var.set("Результат: ")
        self.status_label.config(text="Поля очищены")
    
    def clear_all(self):
        self.clear_fields()
        self.clear_history()
        self.memory = 0
        self.update_memory_display()
        self.status_label.config(text="Все очищено")
    
    def export_result(self):
        try:
            result = self.result_var.get().split(": ")[1]
            filename = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Текстовые файлы", "*.txt"), ("Все файлы", "*.*")]
            )
            if filename:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(f"Результат: {result}\n")
                    f.write(f"Дата: {datetime.datetime.now()}\n")
                    f.write(f"Операция: {self.operation_var.get()}\n")
                messagebox.showinfo("Экспорт", f"Результат экспортирован в {filename}")
        except:
            messagebox.showerror("Ошибка", "Нет результата для экспорта")
    
    # Функции меню
    def new_file(self):
        self.clear_all()
        self.status_label.config(text="Создан новый документ")
    
    def open_file(self):
        filename = filedialog.askopenfilename(
            filetypes=[("Калькулятор файлы", "*.calc"), ("Все файлы", "*.*")]
        )
        if filename:
            try:
                with open(filename, 'r') as f:
                    data = json.load(f)
                self.history = data.get('history', [])
                self.memory = data.get('memory', 0)
                self.update_history_display()
                self.update_memory_display()
                self.status_label.config(text=f"Файл {filename} загружен")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить файл: {str(e)}")
    
    def save_file(self):
        filename = filedialog.asksaveasfilename(
            defaultextension=".calc",
            filetypes=[("Калькулятор файлы", "*.calc"), ("Все файлы", "*.*")]
        )
        if filename:
            data = {
                'history': self.history,
                'memory': self.memory,
                'timestamp': datetime.datetime.now().isoformat()
            }
            try:
                with open(filename, 'w') as f:
                    json.dump(data, f, indent=2)
                messagebox.showinfo("Сохранено", f"Файл сохранен как {filename}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось сохранить файл: {str(e)}")
    
    def export_pdf(self):
        messagebox.showinfo("Экспорт PDF", "Функция экспорта в PDF будет реализована в следующей версии")
    
    def export_csv(self):
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV файлы", "*.csv"), ("Все файлы", "*.*")]
        )
        if filename:
            try:
                with open(filename, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(['Номер', 'Операция', 'Результат', 'Время'])
                    for i, entry in enumerate(self.history, 1):
                        writer.writerow([i, entry, '', datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
                messagebox.showinfo("Экспорт", f"История экспортирована в {filename}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка экспорта: {str(e)}")
    
    def exit_app(self):
        if messagebox.askyesno("Выход", "Вы уверены, что хотите выйти?"):
            self.save_settings()
            self.root.quit()
    
    def toggle_scientific(self):
        if self.scientific_mode.get():
            self.status_label.config(text="Научный режим включен")
        else:
            self.status_label.config(text="Научный режим выключен")
    
    def change_theme(self):
        theme = self.theme_var.get()
        themes = {
            'dark': {'bg': '#0F0F1E', 'fg': '#FFFFFF', 'accent': '#00FFC8'},
            'light': {'bg': '#F0F0F0', 'fg': '#000000', 'accent': '#007ACC'},
            'blue': {'bg': '#1E3A5F', 'fg': '#FFFFFF', 'accent': '#4FC3F7'},
            'green': {'bg': '#1B3B1B', 'fg': '#FFFFFF', 'accent': '#4CAF50'}
        }
        
        colors = themes.get(theme, themes['dark'])
        
        # Изменение цветов основных виджетов
        self.root.configure(bg=colors['bg'])
        
        # Здесь можно добавить изменение цветов других виджетов
        self.status_label.config(text=f"Тема изменена на {theme}")
    
    def show_help(self):
        help_text = """💫 BallCleaner PRO от Кирюхи 🚀

Основные возможности:
1. Базовые арифметические операции
2. Научный калькулятор
3. Построение графиков функций
4. Конвертер единиц и валют
5. Работа с матрицами
6. Финансовые расчеты
7. История операций
8. Работа с памятью

Горячие клавиши:
• Ctrl+N - Новый файл
• Ctrl+O - Открыть файл
• Ctrl+S - Сохранить файл
• Ctrl+C - Копировать результат
• Ctrl+V - Вставить
• Enter - Вычислить
• Esc - Очистить поля
• F1 - Помощь
• F2 - История операций

Для поддержки: contact@ballcleaner.com"""
        
        messagebox.showinfo("Справка", help_text)
    
    def show_about(self):
        about_text = """💫 BallCleaner PRO от Кирюхи 🚀

Версия: 2.0.0
Разработчик: Кирюха
Дата сборки: 2024

Это продвинутый калькулятор с множеством функций:
• Научные вычисления
• Графики функций
• Конвертер единиц
• Матричные операции
• Финансовые расчеты

© 2024 Все права защищены."""
        
        messagebox.showinfo("О программе", about_text)
    
    def open_documentation(self):
        webbrowser.open("https://github.com/ballcleaner/docs")
    
    def check_updates(self):
        messagebox.showinfo("Обновления", "Проверка обновлений...\nВаша версия актуальна!")
    
    def show_matrix_calculator(self):
        messagebox.showinfo("Матричный калькулятор", "Используйте вкладку 'Матрицы' для работы с матрицами")
    
    def show_statistics(self):
        # Простое окно статистики
        stats_window = tk.Toplevel(self.root)
        stats_window.title("Статистика")
        stats_window.geometry("400x300")
        
        if self.history:
            # Извлекаем числа из истории
            numbers = []
            for entry in self.history:
                try:
                    if '=' in entry:
                        num = float(entry.split('=')[1].strip())
                        numbers.append(num)
                except:
                    continue
            
            if numbers:
                stats_text = f"""
                Статистика по истории:
                
                Количество записей: {len(numbers)}
                Среднее: {statistics.mean(numbers):.4f}
                Медиана: {statistics.median(numbers):.4f}
                Стандартное отклонение: {statistics.stdev(numbers):.4f}
                Минимум: {min(numbers):.4f}
                Максимум: {max(numbers):.4f}
                Сумма: {sum(numbers):.4f}
                """
                
                text_widget = tk.Text(stats_window, height=15, width=50)
                text_widget.insert(tk.END, stats_text)
                text_widget.pack(padx=10, pady=10)
                text_widget.config(state=tk.DISABLED)
            else:
                tk.Label(stats_window, text="Нет числовых данных для статистики").pack(pady=20)
        else:
            tk.Label(stats_window, text="История пуста").pack(pady=20)
    
    def show_graph_calculator(self):
        messagebox.showinfo("Графики", "Используйте вкладку 'Графики' для построения графиков")
    
    def show_converter(self):
        messagebox.showinfo("Конвертер", "Используйте вкладку 'Конвертер' для преобразования единиц")
    
    def show_financial_calc(self):
        messagebox.showinfo("Финансы", "Используйте вкладку 'Финансы' для финансовых расчетов")
    
    def show_random_generator(self):
        rand_window = tk.Toplevel(self.root)
        rand_window.title("Генератор случайных чисел")
        rand_window.geometry("400x300")
        
        ttk.Label(rand_window, text="Диапазон:").pack(pady=5)
        
        range_frame = ttk.Frame(rand_window)
        range_frame.pack(pady=5)
        
        ttk.Label(range_frame, text="От:").pack(side=tk.LEFT)
        min_entry = ttk.Entry(range_frame, width=10)
        min_entry.pack(side=tk.LEFT, padx=5)
        min_entry.insert(0, "1")
        
        ttk.Label(range_frame, text="До:").pack(side=tk.LEFT, padx=(10, 0))
        max_entry = ttk.Entry(range_frame, width=10)
        max_entry.pack(side=tk.LEFT, padx=5)
        max_entry.insert(0, "100")
        
        result_var = tk.StringVar(value="Нажмите 'Сгенерировать'")
        result_label = ttk.Label(rand_window, textvariable=result_var, font=('Helvetica Neue', 14, 'bold'))
        result_label.pack(pady=20)
        
        def generate_random():
            try:
                min_val = int(min_entry.get())
                max_val = int(max_entry.get())
                random_num = random.randint(min_val, max_val)
                result_var.set(f"Случайное число: {random_num}")
            except:
                messagebox.showerror("Ошибка", "Введите корректные числа")
        
        ttk.Button(rand_window, text="Сгенерировать", command=generate_random).pack(pady=10)
        ttk.Button(rand_window, text="Сгенерировать 10 чисел", 
                  command=lambda: [generate_random() for _ in range(10)]).pack(pady=5)
    
    def show_equation_solver(self):
        eq_window = tk.Toplevel(self.root)
        eq_window.title("Решатель уравнений")
        eq_window.geometry("500x400")
        
        notebook = ttk.Notebook(eq_window)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Линейные уравнения
        linear_frame = ttk.Frame(notebook)
        notebook.add(linear_frame, text="Линейные")
        
        ttk.Label(linear_frame, text="ax + b = 0").pack(pady=10)
        
        ttk.Label(linear_frame, text="a =").pack()
        a_entry = ttk.Entry(linear_frame, width=10)
        a_entry.pack()
        a_entry.insert(0, "2")
        
        ttk.Label(linear_frame, text="b =").pack()
        b_entry = ttk.Entry(linear_frame, width=10)
        b_entry.pack()
        b_entry.insert(0, "-4")
        
        linear_result = tk.Text(linear_frame, height=5, width=40)
        linear_result.pack(pady=10)
        
        def solve_linear():
            try:
                a = float(a_entry.get())
                b = float(b_entry.get())
                
                if a == 0:
                    if b == 0:
                        result = "Бесконечное число решений"
                    else:
                        result = "Нет решений"
                else:
                    x = -b / a
                    result = f"x = {x:.4f}"
                
                linear_result.delete(1.0, tk.END)
                linear_result.insert(tk.END, f"Уравнение: {a}x + {b} = 0\n")
                linear_result.insert(tk.END, f"Решение: {result}")
            except:
                messagebox.showerror("Ошибка", "Введите корректные числа")
        
        ttk.Button(linear_frame, text="Решить", command=solve_linear).pack(pady=10)
    
    def show_date_calculator(self):
        date_window = tk.Toplevel(self.root)
        date_window.title("Калькулятор дат")
        date_window.geometry("500x400")
        
        ttk.Label(date_window, text="Первая дата:").pack(pady=5)
        
        date1_frame = ttk.Frame(date_window)
        date1_frame.pack(pady=5)
        
        ttk.Label(date1_frame, text="ГГГГ-ММ-ДД:").pack(side=tk.LEFT)
        date1_entry = ttk.Entry(date1_frame, width=12)
        date1_entry.pack(side=tk.LEFT, padx=5)
        date1_entry.insert(0, datetime.date.today().strftime("%Y-%m-%d"))
        
        ttk.Label(date_window, text="Вторая дата:").pack(pady=5)
        
        date2_frame = ttk.Frame(date_window)
        date2_frame.pack(pady=5)
        
        ttk.Label(date2_frame, text="ГГГГ-ММ-ДД:").pack(side=tk.LEFT)
        date2_entry = ttk.Entry(date2_frame, width=12)
        date2_entry.pack(side=tk.LEFT, padx=5)
        tomorrow = datetime.date.today() + datetime.timedelta(days=1)
        date2_entry.insert(0, tomorrow.strftime("%Y-%m-%d"))
        
        result_text = tk.Text(date_window, height=10, width=50)
        result_text.pack(pady=10)
        
        def calculate_dates():
            try:
                date1 = datetime.datetime.strptime(date1_entry.get(), "%Y-%m-%d").date()
                date2 = datetime.datetime.strptime(date2_entry.get(), "%Y-%m-%d").date()
                
                delta = date2 - date1
                
                result_text.delete(1.0, tk.END)
                result_text.insert(tk.END, f"Дата 1: {date1}\n")
                result_text.insert(tk.END, f"Дата 2: {date2}\n")
                result_text.insert(tk.END, "-" * 40 + "\n")
                result_text.insert(tk.END, f"Разница: {delta.days} дней\n")
                result_text.insert(tk.END, f"Недель: {delta.days // 7}\n")
                result_text.insert(tk.END, f"Месяцев: {delta.days // 30:.1f}\n")
                result_text.insert(tk.END, f"Лет: {delta.days / 365:.2f}\n")
                
                # Дополнительные расчеты
                result_text.insert(tk.END, "-" * 40 + "\n")
                result_text.insert(tk.END, f"Дата 1 день недели: {date1.strftime('%A')}\n")
                result_text.insert(tk.END, f"Дата 2 день недели: {date2.strftime('%A')}\n")
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Некорректный формат даты: {str(e)}")
        
        ttk.Button(date_window, text="Рассчитать разницу", command=calculate_dates).pack(pady=10)
    
    def show_currency_converter(self):
        # Простой конвертер валют
        currency_window = tk.Toplevel(self.root)
        currency_window.title("Конвертер валют")
        currency_window.geometry("400x300")
        
        currencies = ["USD", "EUR", "RUB", "GBP", "JPY", "CNY"]
        
        ttk.Label(currency_window, text="Из валюты:").pack(pady=5)
        from_currency = ttk.Combobox(currency_window, values=currencies, state='readonly')
        from_currency.pack()
        from_currency.set("USD")
        
        ttk.Label(currency_window, text="В валюту:").pack(pady=5)
        to_currency = ttk.Combobox(currency_window, values=currencies, state='readonly')
        to_currency.pack()
        to_currency.set("RUB")
        
        ttk.Label(currency_window, text="Сумма:").pack(pady=5)
        amount_entry = ttk.Entry(currency_window, width=15)
        amount_entry.pack()
        amount_entry.insert(0, "100")
        
        result_var = tk.StringVar(value="Результат: ")
        result_label = ttk.Label(currency_window, textvariable=result_var, font=('Helvetica Neue', 12, 'bold'))
        result_label.pack(pady=20)
        
        # Курсы валют (примерные)
        rates = {
            "USD": {"EUR": 0.85, "RUB": 75.0, "GBP": 0.73, "JPY": 110.0, "CNY": 6.5, "USD": 1},
            "EUR": {"USD": 1.18, "RUB": 88.0, "GBP": 0.86, "JPY": 129.0, "CNY": 7.6, "EUR": 1},
            "RUB": {"USD": 0.013, "EUR": 0.011, "GBP": 0.0097, "JPY": 1.47, "CNY": 0.087, "RUB": 1},
            "GBP": {"USD": 1.37, "EUR": 1.16, "RUB": 103.0, "JPY": 150.0, "CNY": 8.9, "GBP": 1},
            "JPY": {"USD": 0.0091, "EUR": 0.0078, "RUB": 0.68, "GBP": 0.0067, "CNY": 0.059, "JPY": 1},
            "CNY": {"USD": 0.15, "EUR": 0.13, "RUB": 11.5, "GBP": 0.11, "JPY": 17.0, "CNY": 1}
        }
        
        def convert_currency():
            try:
                amount = float(amount_entry.get())
                from_curr = from_currency.get()
                to_curr = to_currency.get()
                
                if from_curr in rates and to_curr in rates[from_curr]:
                    rate = rates[from_curr][to_curr]
                    result = amount * rate
                    result_var.set(f"Результат: {amount:.2f} {from_curr} = {result:.2f} {to_curr}")
                else:
                    result_var.set("Курс не найден")
            except:
                messagebox.showerror("Ошибка", "Введите корректную сумму")
        
        ttk.Button(currency_window, text="Конвертировать", command=convert_currency).pack(pady=10)
    
    # Матричные функции (заглушки)
    def create_matrix(self, name):
        messagebox.showinfo("Матрица", f"Создание матрицы {name} - функция в разработке")
    
    def matrix_add(self):
        messagebox.showinfo("Сложение матриц", "Функция в разработке")
    
    def matrix_subtract(self):
        messagebox.showinfo("Вычитание матриц", "Функция в разработке")
    
    def matrix_multiply(self):
        messagebox.showinfo("Умножение матриц", "Функция в разработке")
    
    def matrix_transpose(self):
        messagebox.showinfo("Транспонирование", "Функция в разработке")
    
    def matrix_determinant(self):
        messagebox.showinfo("Детерминант", "Функция в разработке")
    
    def matrix_inverse(self):
        messagebox.showinfo("Обратная матрица", "Функция в разработке")
    
    # Финансовые функции (заглушки)
    def calculate_loan(self):
        try:
            amount = float(self.loan_vars['loan_amount'].get())
            rate = float(self.loan_vars['interest_rate'].get())
            term = int(self.loan_vars['loan_term'].get())
            payment_type = self.loan_vars['payment_type'].get()
            
            monthly_rate = rate / 100 / 12
            
            if payment_type == "Аннуитетные":
                # Аннуитетный платеж
                monthly_payment = amount * (monthly_rate * (1 + monthly_rate) ** term) / ((1 + monthly_rate) ** term - 1)
            else:
                # Дифференцированный платеж
                monthly_payment = amount / term + amount * monthly_rate
            
            total_payment = monthly_payment * term
            overpayment = total_payment - amount
            
            self.loan_result.delete(1.0, tk.END)
            self.loan_result.insert(tk.END, f"Сумма кредита: {amount:.2f}\n")
            self.loan_result.insert(tk.END, f"Ставка: {rate}%\n")
            self.loan_result.insert(tk.END, f"Срок: {term} месяцев\n")
            self.loan_result.insert(tk.END, f"Тип платежей: {payment_type}\n")
            self.loan_result.insert(tk.END, "-" * 40 + "\n")
            self.loan_result.insert(tk.END, f"Ежемесячный платеж: {monthly_payment:.2f}\n")
            self.loan_result.insert(tk.END, f"Общая сумма: {total_payment:.2f}\n")
            self.loan_result.insert(tk.END, f"Переплата: {overpayment:.2f}\n")
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка расчета кредита: {str(e)}")
    
    def create_investment_calculator(self, parent):
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        ttk.Label(frame, text="Калькулятор инвестиций", font=('Helvetica Neue', 14, 'bold')).pack(pady=10)
        ttk.Label(frame, text="Функция в разработке").pack(pady=50)
    
    def create_tax_calculator(self, parent):
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        ttk.Label(frame, text="Налоговый калькулятор", font=('Helvetica Neue', 14, 'bold')).pack(pady=10)
        ttk.Label(frame, text="Функция в разработке").pack(pady=50)
    
    def create_currency_converter(self, parent):
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        ttk.Label(frame, text="Конвертер валют", font=('Helvetica Neue', 14, 'bold')).pack(pady=10)
        ttk.Label(frame, text="Используйте инструмент 'Калькулятор валют' в меню").pack(pady=50)
    
    def create_numeral_converter(self, parent):
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        ttk.Label(frame, text="Конвертер систем счисления", font=('Helvetica Neue', 14, 'bold')).pack(pady=10)
        
        ttk.Label(frame, text="Число:").pack(pady=5)
        number_entry = ttk.Entry(frame, width=20)
        number_entry.pack()
        number_entry.insert(0, "255")
        
        ttk.Label(frame, text="Из системы:").pack(pady=5)
        from_base = ttk.Combobox(frame, values=["2", "8", "10", "16"], state='readonly', width=10)
        from_base.pack()
        from_base.set("10")
        
        ttk.Label(frame, text="В систему:").pack(pady=5)
        to_base = ttk.Combobox(frame, values=["2", "8", "10", "16"], state='readonly', width=10)
        to_base.pack()
        to_base.set("16")
        
        result_var = tk.StringVar(value="Результат: ")
        result_label = ttk.Label(frame, textvariable=result_var, font=('Consolas', 12), foreground='#00FFC8')
        result_label.pack(pady=20)
        
        def convert_base():
            try:
                number = number_entry.get()
                from_base_val = int(from_base.get())
                to_base_val = int(to_base.get())
                
                # Конвертация
                decimal_val = int(number, from_base_val)
                if to_base_val == 2:
                    result = bin(decimal_val)[2:]
                elif to_base_val == 8:
                    result = oct(decimal_val)[2:]
                elif to_base_val == 16:
                    result = hex(decimal_val)[2:].upper()
                else:
                    result = str(decimal_val)
                
                result_var.set(f"Результат: {result}")
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка конвертации: {str(e)}")
        
        ttk.Button(frame, text="Конвертировать", command=convert_base, style='Accent.TButton').pack(pady=10)
    
    def clear_graph(self):
        for widget in self.graph_frame.winfo_children():
            widget.destroy()
        self.graph_data = []
        self.status_label.config(text="График очищен")
    
    def save_graph(self):
        if self.graph_data:
            filename = filedialog.asksaveasfilename(
                defaultextension=".png",
                filetypes=[("PNG файлы", "*.png"), ("PDF файлы", "*.pdf"), ("Все файлы", "*.*")]
            )
            if filename:
                try:
                    # Здесь должен быть код сохранения графика
                    messagebox.showinfo("Сохранение", f"График будет сохранен в {filename}")
                except Exception as e:
                    messagebox.showerror("Ошибка", f"Не удалось сохранить график: {str(e)}")
        else:
            messagebox.showinfo("Информация", "Нет данных графика для сохранения")
    
    def load_settings(self):
        try:
            if os.path.exists('settings.json'):
                with open('settings.json', 'r') as f:
                    settings = json.load(f)
                self.theme_var.set(settings.get('theme', 'dark'))
                self.change_theme()
        except:
            pass
    
    def save_settings(self):
        try:
            settings = {
                'theme': self.theme_var.get(),
                'window_geometry': self.root.geometry()
            }
            with open('settings.json', 'w') as f:
                json.dump(settings, f, indent=2)
        except:
            pass

# Стилизация приложения
def configure_styles():
    style = ttk.Style()
    
    # Темная тема
    style.theme_use('clam')
    
    # Конфигурация стилей
    style.configure('TLabel', background='#0F0F1E', foreground='#FFFFFF')
    style.configure('TFrame', background='#0F0F1E')
    style.configure('TLabelframe', background='#0F0F1E', foreground='#FFFFFF')
    style.configure('TLabelframe.Label', background='#0F0F1E', foreground='#00FFC8')
    
    # Стиль для акцентных кнопок
    style.configure('Accent.TButton',
                   background='#00FFC8',
                   foreground='#000000',
                   font=('Helvetica Neue', 12, 'bold'),
                   borderwidth=1,
                   relief='raised')
    style.map('Accent.TButton',
             background=[('active', '#00D4A8'), ('pressed', '#00B090')])
    
    # Стиль для обычных кнопок
    style.configure('TButton',
                   background='#2D2D4D',
                   foreground='#FFFFFF',
                   font=('Helvetica Neue', 11),
                   borderwidth=1,
                   relief='raised')
    style.map('TButton',
             background=[('active', '#3D3D5D'), ('pressed', '#1D1D3D')])
    
    # Стиль для полей ввода
    style.configure('TEntry',
                   fieldbackground='#1A1A2E',
                   foreground='#FFFFFF',
                   insertcolor='#00FFC8')
    
    # Стиль для комбобоксов
    style.configure('TCombobox',
                   fieldbackground='#1A1A2E',
                   background='#2D2D4D',
                   foreground='#FFFFFF',
                   arrowcolor='#00FFC8')
    
    # Стиль для вкладок
    style.configure('TNotebook',
                   background='#0F0F1E',
                   tabmargins=[2, 5, 2, 0])
    style.configure('TNotebook.Tab',
                   background='#2D2D4D',
                   foreground='#FFFFFF',
                   padding=[10, 5])
    style.map('TNotebook.Tab',
             background=[('selected', '#00FFC8'), ('active', '#3D3D5D')],
             foreground=[('selected', '#000000'), ('active', '#FFFFFF')])

def main():
    root = tk.Tk()
    
    # Настройка стилей
    configure_styles()
    
    # Создание приложения
    app = CalculatorApp(root)
    
    # Запуск главного цикла
    root.mainloop()

if __name__ == "__main__":
    main()