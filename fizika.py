import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import json
import webbrowser
import sqlite3
from datetime import datetime

class PhysicsFormulasApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Физические формулы")
        self.root.geometry("1200x700")
        self.root.configure(bg='#f0f0f0')
        
        # Инициализация базы данных
        self.init_database()
        
        # Загрузка формул
        self.formulas = self.load_formulas()
        self.favorites = self.load_favorites()
        
        self.setup_ui()
        self.apply_styles()
        
    def init_database(self):
        """Инициализация базы данных SQLite"""
        self.conn = sqlite3.connect('physics_formulas.db')
        self.cursor = self.conn.cursor()
        
        # Создание таблицы формул
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS formulas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT,
                subcategory TEXT,
                name TEXT,
                formula TEXT,
                description TEXT,
                units TEXT,
                variables TEXT
            )
        ''')
        
        # Создание таблицы избранного
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS favorites (
                id INTEGER PRIMARY KEY,
                formula_id INTEGER,
                added_date TIMESTAMP,
                FOREIGN KEY (formula_id) REFERENCES formulas (id)
            )
        ''')
        
        # Создание таблицы истории
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                formula_id INTEGER,
                viewed_date TIMESTAMP,
                FOREIGN KEY (formula_id) REFERENCES formulas (id)
            )
        ''')
        
        self.conn.commit()
        
        # Проверяем, есть ли данные в базе
        self.cursor.execute("SELECT COUNT(*) FROM formulas")
        if self.cursor.fetchone()[0] == 0:
            self.populate_database()
    
    def populate_database(self):
        """Заполнение базы данных начальными данными"""
        formulas_data = [
            # Механика
            ('Механика', 'Кинематика', 'Скорость', 'v = s/t', 
             'Средняя скорость при равномерном прямолинейном движении',
             'м/с', 'v - скорость, s - путь, t - время'),
             
            ('Механика', 'Кинематика', 'Ускорение', 'a = (v - v₀)/t',
             'Среднее ускорение',
             'м/с²', 'a - ускорение, v - конечная скорость, v₀ - начальная скорость, t - время'),
             
            ('Механика', 'Динамика', 'Второй закон Ньютона', 'F = ma',
             'Основной закон динамики',
             'Н (ньютон)', 'F - сила, m - масса, a - ускорение'),
             
            ('Механика', 'Динамика', 'Закон всемирного тяготения', 'F = G * (m₁m₂)/r²',
             'Сила гравитационного притяжения',
             'Н', 'F - сила притяжения, G - гравитационная постоянная, m₁,m₂ - массы, r - расстояние'),
             
            # Термодинамика
            ('Термодинамика', 'Основные законы', 'Уравнение состояния идеального газа', 'PV = nRT',
             'Уравнение Менделеева-Клапейрона',
             'P - Па, V - м³, T - K', 'P - давление, V - объем, n - количество вещества, R - газовая постоянная, T - температура'),
             
            ('Термодинамика', 'Основные законы', 'Первый закон термодинамики', 'ΔU = Q - A',
             'Закон сохранения энергии в термодинамике',
             'Дж', 'ΔU - изменение внутренней энергии, Q - количество теплоты, A - работа'),
             
            # Электродинамика
            ('Электродинамика', 'Электростатика', 'Закон Кулона', 'F = k * (|q₁q₂|)/r²',
             'Сила взаимодействия точечных зарядов',
             'Н', 'F - сила, k - коэффициент, q₁,q₂ - заряды, r - расстояние'),
             
            ('Электродинамика', 'Электростатика', 'Напряженность электрического поля', 'E = F/q',
             'Силовая характеристика электрического поля',
             'Н/Кл или В/м', 'E - напряженность, F - сила, q - заряд'),
             
            # Оптика
            ('Оптика', 'Геометрическая оптика', 'Формула тонкой линзы', '1/F = 1/d + 1/f',
             'Формула для расчета положения изображения',
             'м⁻¹', 'F - фокусное расстояние, d - расстояние до предмета, f - расстояние до изображения'),
             
            # Квантовая физика
            ('Квантовая физика', 'Основные формулы', 'Энергия фотона', 'E = hν',
             'Энергия кванта электромагнитного излучения',
             'Дж', 'E - энергия, h - постоянная Планка, ν - частота'),
             
            ('Квантовая физика', 'Основные формулы', 'Формула де Бройля', 'λ = h/p',
             'Длина волны материальной частицы',
             'м', 'λ - длина волны, h - постоянная Планка, p - импульс'),
        ]
        
        for formula in formulas_data:
            self.cursor.execute('''
                INSERT INTO formulas (category, subcategory, name, formula, description, units, variables)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', formula)
        
        self.conn.commit()
    
    def load_formulas(self):
        """Загрузка формул из базы данных"""
        self.cursor.execute('''
            SELECT id, category, subcategory, name, formula, description, units, variables 
            FROM formulas 
            ORDER BY category, subcategory, name
        ''')
        
        formulas = {}
        for row in self.cursor.fetchall():
            formula_id, category, subcategory, name, formula, description, units, variables = row
            
            if category not in formulas:
                formulas[category] = {}
            
            if subcategory not in formulas[category]:
                formulas[category][subcategory] = []
            
            formulas[category][subcategory].append({
                'id': formula_id,
                'name': name,
                'formula': formula,
                'description': description,
                'units': units,
                'variables': variables
            })
        
        return formulas
    
    def load_favorites(self):
        """Загрузка избранных формул"""
        self.cursor.execute('SELECT formula_id FROM favorites')
        return [row[0] for row in self.cursor.fetchall()]
    
    def setup_ui(self):
        """Настройка пользовательского интерфейса"""
        # Основные фреймы
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Левая панель (навигация)
        left_frame = ttk.Frame(main_frame, width=250)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        left_frame.pack_propagate(False)
        
        # Правая панель (отображение)
        right_frame = ttk.Frame(main_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Поиск
        search_frame = ttk.Frame(left_frame)
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(search_frame, text="Поиск формулы:").pack(anchor=tk.W)
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self.on_search)
        self.search_entry = ttk.Entry(search_frame, textvariable=self.search_var)
        self.search_entry.pack(fill=tk.X, pady=(5, 0))
        
        # Категории
        categories_frame = ttk.LabelFrame(left_frame, text="Категории")
        categories_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        self.category_listbox = tk.Listbox(categories_frame, bg='white')
        self.category_listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        for category in self.formulas.keys():
            self.category_listbox.insert(tk.END, category)
        
        self.category_listbox.bind('<<ListboxSelect>>', self.on_category_select)
        
        # Избранное
        favorites_frame = ttk.LabelFrame(left_frame, text="Избранное")
        favorites_frame.pack(fill=tk.BOTH, pady=(0, 10))
        
        self.favorites_listbox = tk.Listbox(favorites_frame, bg='white', height=5)
        self.favorites_listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.favorites_listbox.bind('<<ListboxSelect>>', self.on_favorite_select)
        
        # Кнопки управления
        buttons_frame = ttk.Frame(left_frame)
        buttons_frame.pack(fill=tk.X)
        
        ttk.Button(buttons_frame, text="Добавить формулу", 
                  command=self.add_formula).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 2))
        ttk.Button(buttons_frame, text="Калькулятор", 
                  command=self.open_calculator).pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Область отображения формулы
        self.formula_display = tk.Text(right_frame, wrap=tk.WORD, 
                                      font=('Arial', 11), bg='white')
        self.formula_display.pack(fill=tk.BOTH, expand=True)
        
        # Панель информации
        info_frame = ttk.Frame(right_frame)
        info_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.info_label = ttk.Label(info_frame, text="Выберите категорию и формулу")
        self.info_label.pack(side=tk.LEFT)
        
        self.favorite_btn = ttk.Button(info_frame, text="★ Добавить в избранное", 
                                      command=self.toggle_favorite)
        self.favorite_btn.pack(side=tk.RIGHT)
        
        # Текущая выбранная формула
        self.current_formula = None
        
    def apply_styles(self):
        """Применение стилей"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Настраиваем цвета
        style.configure('TFrame', background='#f0f0f0')
        style.configure('TLabel', background='#f0f0f0', font=('Arial', 10))
        style.configure('TButton', font=('Arial', 10))
        style.configure('TLabelframe', background='#f0f0f0', font=('Arial', 10, 'bold'))
        style.configure('TLabelframe.Label', background='#f0f0f0', font=('Arial', 10, 'bold'))
        
    def on_search(self, *args):
        """Обработка поиска"""
        search_term = self.search_var.get().lower()
        
        if not search_term:
            return
        
        # Очищаем текущее отображение
        self.formula_display.delete(1.0, tk.END)
        
        results = []
        for category, subcats in self.formulas.items():
            for subcat, formulas in subcats.items():
                for formula in formulas:
                    if (search_term in formula['name'].lower() or 
                        search_term in formula['description'].lower() or
                        search_term in formula['formula'].lower()):
                        results.append(formula)
        
        if results:
            self.display_search_results(results)
        else:
            self.formula_display.insert(tk.END, "Ничего не найдено.")
    
    def display_search_results(self, results):
        """Отображение результатов поиска"""
        self.formula_display.delete(1.0, tk.END)
        
        for formula in results:
            self.formula_display.insert(tk.END, f"📌 {formula['name']}\n", 'title')
            self.formula_display.insert(tk.END, f"Формула: {formula['formula']}\n", 'formula')
            self.formula_display.insert(tk.END, f"Описание: {formula['description']}\n")
            self.formula_display.insert(tk.END, f"Единицы измерения: {formula['units']}\n")
            self.formula_display.insert(tk.END, f"Переменные: {formula['variables']}\n")
            self.formula_display.insert(tk.END, "-"*50 + "\n\n")
        
        # Добавляем теги для форматирования
        self.formula_display.tag_config('title', font=('Arial', 12, 'bold'))
        self.formula_display.tag_config('formula', font=('Arial', 11, 'italic'), foreground='blue')
    
    def on_category_select(self, event):
        """Обработка выбора категории"""
        selection = self.category_listbox.curselection()
        if not selection:
            return
        
        category = self.category_listbox.get(selection[0])
        
        # Создаем Treeview для подкатегорий и формул
        self.create_formula_tree(category)
    
    def create_formula_tree(self, category):
        """Создание дерева формул для выбранной категории"""
        # Очищаем правую панель
        for widget in self.formula_display.winfo_children():
            widget.destroy()
        
        # Создаем Treeview
        columns = ('Название', 'Формула')
        tree = ttk.Treeview(self.formula_display, columns=columns, show='tree headings')
        
        # Настраиваем столбцы
        tree.heading('#0', text='Раздел')
        tree.column('#0', width=200)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=200)
        
        # Заполняем дерево
        for subcategory, formulas in self.formulas[category].items():
            parent = tree.insert('', tk.END, text=subcategory, open=True)
            for formula in formulas:
                tree.insert(parent, tk.END, 
                           text=formula['name'],
                           values=(formula['formula'],),
                           tags=(str(formula['id']),))
        
        tree.pack(fill=tk.BOTH, expand=True)
        
        # Привязываем событие выбора
        tree.bind('<<TreeviewSelect>>', lambda e: self.on_formula_select(tree))
        
        # Сохраняем ссылку на дерево
        self.current_tree = tree
    
    def on_formula_select(self, tree):
        """Обработка выбора формулы из дерева"""
        selection = tree.selection()
        if not selection:
            return
        
        item_id = selection[0]
        formula_id = tree.item(item_id, 'tags')[0]
        
        # Получаем информацию о формуле
        self.cursor.execute('SELECT * FROM formulas WHERE id = ?', (formula_id,))
        formula_data = self.cursor.fetchone()
        
        if formula_data:
            self.display_formula_details(formula_data)
            self.add_to_history(formula_id)
    
    def display_formula_details(self, formula_data):
        """Отображение деталей формулы"""
        # Очищаем основное окно
        for widget in self.formula_display.winfo_children():
            widget.destroy()
        
        # Создаем фрейм для отображения
        details_frame = tk.Frame(self.formula_display, bg='white')
        details_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        formula_id, category, subcategory, name, formula, description, units, variables = formula_data
        
        # Сохраняем текущую формулу
        self.current_formula = {
            'id': formula_id,
            'name': name,
            'formula': formula,
            'description': description
        }
        
        # Обновляем кнопку избранного
        self.update_favorite_button(formula_id)
        
        # Отображаем информацию
        tk.Label(details_frame, text=name, 
                font=('Arial', 16, 'bold'), bg='white').pack(anchor=tk.W, pady=(0, 20))
        
        tk.Label(details_frame, text=f"📐 Формула:", 
                font=('Arial', 12, 'bold'), bg='white').pack(anchor=tk.W)
        tk.Label(details_frame, text=formula, 
                font=('Arial', 14, 'italic'), fg='blue', bg='white').pack(anchor=tk.W, pady=(0, 10))
        
        tk.Label(details_frame, text=f"📖 Описание:", 
                font=('Arial', 12, 'bold'), bg='white').pack(anchor=tk.W)
        tk.Label(details_frame, text=description, 
                font=('Arial', 11), bg='white', wraplength=800, justify=tk.LEFT).pack(anchor=tk.W, pady=(0, 10))
        
        tk.Label(details_frame, text=f"📊 Единицы измерения:", 
                font=('Arial', 12, 'bold'), bg='white').pack(anchor=tk.W)
        tk.Label(details_frame, text=units, 
                font=('Arial', 11), bg='white').pack(anchor=tk.W, pady=(0, 10))
        
        tk.Label(details_frame, text=f"🔢 Переменные:", 
                font=('Arial', 12, 'bold'), bg='white').pack(anchor=tk.W)
        tk.Label(details_frame, text=variables, 
                font=('Arial', 11), bg='white').pack(anchor=tk.W, pady=(0, 10))
        
        tk.Label(details_frame, text=f"📁 Категория: {category} → {subcategory}", 
                font=('Arial', 10), fg='gray', bg='white').pack(anchor=tk.W, pady=(20, 0))
    
    def update_favorite_button(self, formula_id):
        """Обновление кнопки избранного"""
        if formula_id in self.favorites:
            self.favorite_btn.config(text="★ Удалить из избранного")
        else:
            self.favorite_btn.config(text="★ Добавить в избранное")
    
    def toggle_favorite(self):
        """Добавление/удаление из избранного"""
        if not self.current_formula:
            return
        
        formula_id = self.current_formula['id']
        
        if formula_id in self.favorites:
            # Удаляем из избранного
            self.cursor.execute('DELETE FROM favorites WHERE formula_id = ?', (formula_id,))
            self.favorites.remove(formula_id)
            messagebox.showinfo("Избранное", "Формула удалена из избранного")
        else:
            # Добавляем в избранное
            self.cursor.execute('INSERT INTO favorites (formula_id, added_date) VALUES (?, ?)',
                               (formula_id, datetime.now()))
            self.favorites.append(formula_id)
            messagebox.showinfo("Избранное", "Формула добавлена в избранное")
        
        self.conn.commit()
        self.update_favorite_button(formula_id)
        self.update_favorites_list()
    
    def update_favorites_list(self):
        """Обновление списка избранного"""
        self.favorites_listbox.delete(0, tk.END)
        
        for formula_id in self.favorites:
            self.cursor.execute('SELECT name FROM formulas WHERE id = ?', (formula_id,))
            name = self.cursor.fetchone()[0]
            self.favorites_listbox.insert(tk.END, name)
    
    def on_favorite_select(self, event):
        """Обработка выбора из избранного"""
        selection = self.favorites_listbox.curselection()
        if not selection:
            return
        
        formula_name = self.favorites_listbox.get(selection[0])
        
        # Находим формулу
        self.cursor.execute('SELECT * FROM formulas WHERE name = ?', (formula_name,))
        formula_data = self.cursor.fetchone()
        
        if formula_data:
            self.display_formula_details(formula_data)
    
    def add_to_history(self, formula_id):
        """Добавление просмотра в историю"""
        self.cursor.execute('INSERT INTO history (formula_id, viewed_date) VALUES (?, ?)',
                           (formula_id, datetime.now()))
        self.conn.commit()
    
    def add_formula(self):
        """Открытие окна добавления новой формулы"""
        AddFormulaWindow(self.root, self)
    
    def open_calculator(self):
        """Открытие калькулятора"""
        CalculatorWindow(self.root)
    
    def refresh_formulas(self):
        """Обновление списка формул"""
        self.formulas = self.load_formulas()
        self.favorites = self.load_favorites()
        self.update_favorites_list()


class AddFormulaWindow:
    def __init__(self, parent, app):
        self.app = app
        self.window = tk.Toplevel(parent)
        self.window.title("Добавить новую формулу")
        self.window.geometry("500x600")
        self.window.grab_set()
        
        self.setup_ui()
    
    def setup_ui(self):
        """Настройка интерфейса окна добавления"""
        main_frame = ttk.Frame(self.window, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Категория
        ttk.Label(main_frame, text="Категория:").pack(anchor=tk.W, pady=(0, 5))
        self.category_var = tk.StringVar()
        self.category_combo = ttk.Combobox(main_frame, textvariable=self.category_var,
                                          values=list(self.app.formulas.keys()))
        self.category_combo.pack(fill=tk.X, pady=(0, 10))
        
        # Подкатегория
        ttk.Label(main_frame, text="Подкатегория:").pack(anchor=tk.W, pady=(0, 5))
        self.subcategory_entry = ttk.Entry(main_frame)
        self.subcategory_entry.pack(fill=tk.X, pady=(0, 10))
        
        # Название
        ttk.Label(main_frame, text="Название формулы:").pack(anchor=tk.W, pady=(0, 5))
        self.name_entry = ttk.Entry(main_frame)
        self.name_entry.pack(fill=tk.X, pady=(0, 10))
        
        # Формула
        ttk.Label(main_frame, text="Формула:").pack(anchor=tk.W, pady=(0, 5))
        self.formula_entry = ttk.Entry(main_frame)
        self.formula_entry.pack(fill=tk.X, pady=(0, 10))
        
        # Описание
        ttk.Label(main_frame, text="Описание:").pack(anchor=tk.W, pady=(0, 5))
        self.description_text = tk.Text(main_frame, height=4)
        self.description_text.pack(fill=tk.X, pady=(0, 10))
        
        # Единицы измерения
        ttk.Label(main_frame, text="Единицы измерения:").pack(anchor=tk.W, pady=(0, 5))
        self.units_entry = ttk.Entry(main_frame)
        self.units_entry.pack(fill=tk.X, pady=(0, 10))
        
        # Переменные
        ttk.Label(main_frame, text="Переменные (через запятую):").pack(anchor=tk.W, pady=(0, 5))
        self.variables_entry = ttk.Entry(main_frame)
        self.variables_entry.pack(fill=tk.X, pady=(0, 20))
        
        # Кнопки
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.pack(fill=tk.X)
        
        ttk.Button(buttons_frame, text="Добавить", 
                  command=self.save_formula).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        ttk.Button(buttons_frame, text="Отмена", 
                  command=self.window.destroy).pack(side=tk.LEFT, fill=tk.X, expand=True)
    
    def save_formula(self):
        """Сохранение новой формулы"""
        # Получаем данные
        category = self.category_var.get()
        subcategory = self.subcategory_entry.get()
        name = self.name_entry.get()
        formula = self.formula_entry.get()
        description = self.description_text.get(1.0, tk.END).strip()
        units = self.units_entry.get()
        variables = self.variables_entry.get()
        
        # Проверяем заполненность
        if not all([category, subcategory, name, formula, description]):
            messagebox.showerror("Ошибка", "Заполните все обязательные поля!")
            return
        
        # Сохраняем в базу данных
        self.app.cursor.execute('''
            INSERT INTO formulas (category, subcategory, name, formula, description, units, variables)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (category, subcategory, name, formula, description, units, variables))
        
        self.app.conn.commit()
        
        # Обновляем приложение
        self.app.refresh_formulas()
        
        messagebox.showinfo("Успех", "Формула успешно добавлена!")
        self.window.destroy()


class CalculatorWindow:
    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Физический калькулятор")
        self.window.geometry("400x500")
        
        self.setup_ui()
    
    def setup_ui(self):
        """Настройка интерфейса калькулятора"""
        main_frame = ttk.Frame(self.window, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Выбор формулы
        ttk.Label(main_frame, text="Выберите формулу:").pack(anchor=tk.W, pady=(0, 5))
        
        self.formula_var = tk.StringVar()
        formulas = [
            "v = s/t (Скорость)",
            "a = (v - v₀)/t (Ускорение)",
            "F = ma (Сила)",
            "E = mc² (Энергия)"
        ]
        
        self.formula_combo = ttk.Combobox(main_frame, textvariable=self.formula_var,
                                         values=formulas)
        self.formula_combo.pack(fill=tk.X, pady=(0, 20))
        self.formula_combo.set(formulas[0])
        
        # Поля для переменных
        self.variables_frame = ttk.Frame(main_frame)
        self.variables_frame.pack(fill=tk.X, pady=(0, 20))
        
        self.create_variable_fields("v = s/t")
        
        # Привязываем событие изменения формулы
        self.formula_combo.bind('<<ComboboxSelected>>', self.on_formula_change)
        
        # Кнопка расчета
        ttk.Button(main_frame, text="Рассчитать", 
                  command=self.calculate).pack(fill=tk.X, pady=(0, 20))
        
        # Результат
        ttk.Label(main_frame, text="Результат:").pack(anchor=tk.W, pady=(0, 5))
        self.result_text = tk.Text(main_frame, height=4, state=tk.DISABLED)
        self.result_text.pack(fill=tk.X)
    
    def create_variable_fields(self, formula):
        """Создание полей для переменных"""
        # Очищаем фрейм
        for widget in self.variables_frame.winfo_children():
            widget.destroy()
        
        # Создаем поля в зависимости от формулы
        if "v = s/t" in formula:
            ttk.Label(self.variables_frame, text="Путь (s):").pack(anchor=tk.W)
            self.var1_entry = ttk.Entry(self.variables_frame)
            self.var1_entry.pack(fill=tk.X, pady=(0, 10))
            
            ttk.Label(self.variables_frame, text="Время (t):").pack(anchor=tk.W)
            self.var2_entry = ttk.Entry(self.variables_frame)
            self.var2_entry.pack(fill=tk.X)
        
        elif "F = ma" in formula:
            ttk.Label(self.variables_frame, text="Масса (m):").pack(anchor=tk.W)
            self.var1_entry = ttk.Entry(self.variables_frame)
            self.var1_entry.pack(fill=tk.X, pady=(0, 10))
            
            ttk.Label(self.variables_frame, text="Ускорение (a):").pack(anchor=tk.W)
            self.var2_entry = ttk.Entry(self.variables_frame)
            self.var2_entry.pack(fill=tk.X)
    
    def on_formula_change(self, event):
        """Обработка изменения формулы"""
        formula = self.formula_var.get()
        self.create_variable_fields(formula)
    
    def calculate(self):
        """Выполнение расчета"""
        formula = self.formula_var.get()
        
        try:
            if "v = s/t" in formula:
                s = float(self.var1_entry.get())
                t = float(self.var2_entry.get())
                result = s / t
                self.show_result(f"Скорость v = s/t\nv = {s} / {t} = {result:.2f} м/с")
            
            elif "F = ma" in formula:
                m = float(self.var1_entry.get())
                a = float(self.var2_entry.get())
                result = m * a
                self.show_result(f"Сила F = ma\nF = {m} * {a} = {result:.2f} Н")
        
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректные числовые значения!")
        except ZeroDivisionError:
            messagebox.showerror("Ошибка", "Деление на ноль!")
    
    def show_result(self, text):
        """Отображение результата"""
        self.result_text.config(state=tk.NORMAL)
        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(1.0, text)
        self.result_text.config(state=tk.DISABLED)


def main():
    root = tk.Tk()
    app = PhysicsFormulasApp(root)
    root.mainloop()
    
    # Закрываем соединение с БД при выходе
    if hasattr(app, 'conn'):
        app.conn.close()


if __name__ == "__main__":
    main()