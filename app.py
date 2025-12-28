import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from cipher import LightweightCipher
from lsb import LSBSteganography


class StegoApp(tk.Tk):
    """GUI приложение для стеганографии"""

    def __init__(self):
        super().__init__()

        self.title("Стеганография LSB: файл в PNG/BMP")
        self.geometry("700x500")
        self.resizable(False, False)

        self.mode = tk.StringVar(value="encode")
        self.cover_path = tk.StringVar()
        self.secret_path = tk.StringVar()
        self.stego_path = tk.StringVar()
        self.output_path = tk.StringVar()
        self.password = tk.StringVar()

        self._build_ui()

    def _build_ui(self):
        """Построение интерфейса"""
        mode_frame = ttk.LabelFrame(self, text="Режим работы", padding=10)
        mode_frame.pack(fill='x', padx=10, pady=5)

        ttk.Radiobutton(
            mode_frame, text="Сокрытие (encode)",
            variable=self.mode, value="encode",
            command=self._update_mode
        ).pack(side='left', padx=5)

        ttk.Radiobutton(
            mode_frame, text="Извлечение (decode)",
            variable=self.mode, value="decode",
            command=self._update_mode
        ).pack(side='left', padx=5)

        files_frame = ttk.LabelFrame(self, text="Файлы", padding=10)
        files_frame.pack(fill='x', padx=10, pady=5)

        self.cover_label = ttk.Label(files_frame, text="Контейнер PNG/BMP:")
        self.cover_label.grid(row=0, column=0, sticky='w', pady=3)
        self.cover_entry = ttk.Entry(files_frame, textvariable=self.cover_path, width=50)
        self.cover_entry.grid(row=0, column=1, padx=5, pady=3)
        ttk.Button(files_frame, text="Обзор", command=self._browse_cover).grid(row=0, column=2, pady=3)

        self.secret_label = ttk.Label(files_frame, text="Скрываемый файл:")
        self.secret_label.grid(row=1, column=0, sticky='w', pady=3)
        self.secret_entry = ttk.Entry(files_frame, textvariable=self.secret_path, width=50)
        self.secret_entry.grid(row=1, column=1, padx=5, pady=3)
        self.secret_btn = ttk.Button(files_frame, text="Обзор", command=self._browse_secret)
        self.secret_btn.grid(row=1, column=2, pady=3)

        self.stego_label = ttk.Label(files_frame, text="Стего PNG/BMP:")
        self.stego_entry = ttk.Entry(files_frame, textvariable=self.stego_path, width=50)
        self.stego_btn = ttk.Button(files_frame, text="Обзор", command=self._browse_stego)

        ttk.Label(files_frame, text="Выходной файл:").grid(row=3, column=0, sticky='w', pady=3)
        ttk.Entry(files_frame, textvariable=self.output_path, width=50).grid(row=3, column=1, padx=5, pady=3)
        ttk.Button(files_frame, text="Обзор", command=self._browse_output).grid(row=3, column=2, pady=3)

        ttk.Label(files_frame, text="Пароль (опционально):").grid(row=4, column=0, sticky='w', pady=3)
        ttk.Entry(files_frame, textvariable=self.password, width=50, show="*").grid(row=4, column=1, padx=5, pady=3)

        action_frame = ttk.Frame(self)
        action_frame.pack(fill='x', padx=10, pady=5)

        ttk.Button(action_frame, text="Выполнить", command=self._run).pack(side='left', padx=5)
        ttk.Button(action_frame, text="Оценить вместимость", command=self._show_capacity).pack(side='left', padx=5)
        ttk.Button(action_frame, text="Очистить лог", command=self._clear_log).pack(side='left', padx=5)

        log_frame = ttk.LabelFrame(self, text="Журнал событий", padding=5)
        log_frame.pack(fill='both', expand=True, padx=10, pady=5)

        self.log_text = tk.Text(log_frame, height=10, state='disabled', wrap='word')
        self.log_text.pack(fill='both', expand=True, side='left')

        scrollbar = ttk.Scrollbar(log_frame, command=self.log_text.yview)
        scrollbar.pack(side='right', fill='y')
        self.log_text.config(yscrollcommand=scrollbar.set)

        self._update_mode()

    def _update_mode(self):
        """Обновление видимости элементов"""
        mode = self.mode.get()

        if mode == "encode":
            self.cover_label.config(text="Контейнер PNG/BMP:")
            self.cover_entry.grid(row=0, column=1, padx=5, pady=3)

            self.secret_label.grid(row=1, column=0, sticky='w', pady=3)
            self.secret_entry.grid(row=1, column=1, padx=5, pady=3)
            self.secret_btn.grid(row=1, column=2, pady=3)

            self.stego_label.grid_forget()
            self.stego_entry.grid_forget()
            self.stego_btn.grid_forget()
        else:
            self.cover_label.grid_forget()
            self.cover_entry.grid_forget()

            self.secret_label.grid_forget()
            self.secret_entry.grid_forget()
            self.secret_btn.grid_forget()

            self.stego_label.config(text="Стего PNG/BMP (вход):")
            self.stego_label.grid(row=0, column=0, sticky='w', pady=3)
            self.stego_entry.grid(row=0, column=1, padx=5, pady=3)
            self.stego_btn.grid(row=0, column=2, pady=3)

    def _browse_cover(self):
        path = filedialog.askopenfilename(
            title="Выберите контейнер",
            filetypes=[
                ("Изображения PNG/BMP", "*.png *.bmp"),
                ("PNG изображения", "*.png"),
                ("BMP изображения", "*.bmp"),
                ("Все файлы", "*.*")
            ]
        )
        if path:
            self.cover_path.set(path)

    def _browse_secret(self):
        path = filedialog.askopenfilename(
            title="Выберите скрываемый файл",
            filetypes=[("Текстовые файлы", "*.txt"), ("Все файлы", "*.*")]
        )
        if path:
            self.secret_path.set(path)

    def _browse_stego(self):
        path = filedialog.askopenfilename(
            title="Выберите стего изображение",
            filetypes=[
                ("Изображения PNG/BMP", "*.png *.bmp"),
                ("PNG изображения", "*.png"),
                ("BMP изображения", "*.bmp"),
                ("Все файлы", "*.*")
            ]
        )
        if path:
            self.stego_path.set(path)

    def _browse_output(self):
        mode = self.mode.get()
        if mode == "encode":
            path = filedialog.asksaveasfilename(
                title="Сохранить стего изображение",
                defaultextension=".png",
                filetypes=[
                    ("PNG изображения", "*.png"),
                    ("BMP изображения", "*.bmp"),
                    ("Все файлы", "*.*")
                ]
            )
        else:
            path = filedialog.asksaveasfilename(
                title="Сохранить извлечённый файл",
                defaultextension=".txt",
                filetypes=[("Текстовые файлы", "*.txt"), ("Все файлы", "*.*")]
            )
        if path:
            self.output_path.set(path)

    def _log(self, message: str):
        """Добавить сообщение в лог"""
        self.log_text.config(state='normal')
        self.log_text.insert('end', message)
        self.log_text.see('end')
        self.log_text.config(state='disabled')

    def _clear_log(self):
        """Очистить лог"""
        self.log_text.config(state='normal')
        self.log_text.delete('1.0', 'end')
        self.log_text.config(state='disabled')

    def _show_capacity(self):
        """Показать вместимость контейнера"""
        cover = self.cover_path.get()
        if not cover:
            messagebox.showerror("Ошибка", "Укажите путь к контейнеру PNG/BMP")
            return

        try:
            bits, bytes_cap = LSBSteganography.get_capacity(cover)
            self._log(f"[ВМЕСТИМОСТЬ] Контейнер: {cover}")
            self._log(f"  Всего бит: {bits}")
            self._log(f"  Полезная нагрузка: {bytes_cap} байт ({bytes_cap / 1024:.2f} КБ)")
            messagebox.showinfo(
                "Вместимость контейнера",
                f"Максимальная полезная нагрузка:{bytes_cap} байт ({bytes_cap / 1024:.2f} КБ)"
            )
        except Exception as e:
            self._log(f"[ОШИБКА] {str(e)}")
            messagebox.showerror("Ошибка", str(e))

    def _run(self):
        """Запуск операции"""
        mode = self.mode.get()
        password = self.password.get()

        try:
            if mode == "encode":
                self._run_encode(password)
            else:
                self._run_decode(password)
        except Exception as e:
            self._log(f"[ОШИБКА] {str(e)}")
            messagebox.showerror("Ошибка", str(e))

    def _run_encode(self, password: str):
        """Сокрытие данных"""
        cover = self.cover_path.get()
        secret = self.secret_path.get()
        output = self.output_path.get()

        if not all([cover, secret, output]):
            raise ValueError("Заполните все поля")

        with open(secret, 'r', encoding='utf-8') as f:
            secret_text = f.read()
        secret_data = secret_text.encode('utf-8')

        self._log("[ENCODE] Начало сокрытия...")
        self._log(f"  Контейнер: {cover}")
        self._log(f"  Скрываемый файл: {secret} ({len(secret_data)} байт)")
        self._log(f"  Пароль: {'задан' if password else 'не задан'}")

        cipher = LightweightCipher(password) if password else None
        capacity, used = LSBSteganography.hide(cover, secret_data, output, cipher)

        self._log(f"  Вместимость: {capacity} байт")
        self._log(f"  Использовано: {used} байт ({used / capacity * 100:.1f}%)")
        self._log(f"  Выход: {output}")
        self._log("[ENCODE] Успешно завершено!")
        self._log("")  # Пустая строка для разделения

        messagebox.showinfo(
            "Сокрытие завершено",
            f"Файл успешно встроен! Использовано: {used} / {capacity} байт"
        )

    def _run_decode(self, password: str):
        """Извлечение данных"""
        stego = self.stego_path.get()
        output = self.output_path.get()

        if not all([stego, output]):
            raise ValueError("Заполните все поля")

        self._log("[DECODE] Начало извлечения...")
        self._log(f"  Стего PNG: {stego}")
        self._log(f"  Пароль: {'задан' if password else 'не задан'}")

        cipher = LightweightCipher(password) if password else None
        decrypted_data = LSBSteganography.extract(stego, cipher)

        try:
            decrypted_text = decrypted_data.decode('utf-8')
        except UnicodeDecodeError:
            raise ValueError("Ошибка декодирования UTF-8. Возможно, неверный пароль.")

        with open(output, 'w', encoding='utf-8') as f:
            f.write(decrypted_text)

        self._log(f"  Извлечено: {len(decrypted_data)} байт")
        self._log(f"  Выход: {output}")
        self._log("[DECODE] Успешно завершено!")
        self._log("")  # Пустая строка для разделения

        messagebox.showinfo(
            "Извлечение завершено",
            f"Файл успешно извлечён! Размер: {len(decrypted_data)} байт"
        )