import tkinter as tk
from tkinter import ttk, colorchooser
from datetime import datetime

from PIL import ImageDraw, ImageTk

from data_visual import render_chart, CMAPS, DEFAULT_CMAP, ALL_COLS, CANVAS_WIDTH, CANVAS_HEIGHT
import dataset

# Индивидуализация (ID 70225702, рекурсивная сумма = 7):
# Толщина по умолчанию: 7 // 2 + 5 = 8
# Цвет по умолчанию: последние 6 цифр = 225702 → R=22, G=57, B=2 → #163902
DEFAULT_THICKNESS = 8
DEFAULT_COLOR = '#163902'


class DrawApp:
    def __init__(self, root):
        self.root = root
        self.root.title('Задание 4 — Рисование на графике')

        self.x_col = dataset.NUMERIC_COLS[0]
        self.y_col = dataset.NUMERIC_COLS[1] if len(dataset.NUMERIC_COLS) > 1 else dataset.NUMERIC_COLS[0]
        self.cmap_var = tk.StringVar(value=DEFAULT_CMAP)

        self.draw_mode = False
        self.pen_color = DEFAULT_COLOR
        self.pen_thickness = tk.IntVar(value=DEFAULT_THICKNESS)

        self._strokes = []         # список завершённых штрихов; каждый штрих — список точек (x, y)
        self._current_stroke = []  # точки штриха, который рисуется прямо сейчас
        self._chart_img = None     # PIL-изображение текущего графика без рисунков

        self._build_ui()
        self._update_chart()

    def _build_ui(self):
        top = tk.Frame(self.root)
        top.pack(side=tk.TOP, fill=tk.X, padx=4, pady=4)

        tk.Label(top, text='Цветовая схема:').pack(side=tk.LEFT)
        cb = ttk.Combobox(top, textvariable=self.cmap_var, values=CMAPS, width=14, state='readonly')
        cb.pack(side=tk.LEFT, padx=4)
        cb.bind('<<ComboboxSelected>>', lambda e: self._update_chart())

        tk.Label(top, text='  ').pack(side=tk.LEFT)

        self.draw_btn = tk.Button(top, text='✏ Рисовать', relief=tk.RAISED,
                                  command=self._toggle_draw)
        self.draw_btn.pack(side=tk.LEFT, padx=4)

        self.color_btn = tk.Button(top, bg=self.pen_color, width=3,
                                   command=self._pick_color, relief=tk.RAISED)
        self.color_btn.pack(side=tk.LEFT, padx=2)

        tk.Label(top, text='Толщина:').pack(side=tk.LEFT, padx=(4, 0))
        tk.Spinbox(top, from_=1, to=50, width=4, textvariable=self.pen_thickness).pack(side=tk.LEFT)

        tk.Button(top, text='Сохранить', command=self._save).pack(side=tk.RIGHT)

        mid = tk.Frame(self.root)
        mid.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        left = tk.Frame(mid)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=2)
        tk.Label(left, text='Ось Y', font=('Arial', 9, 'bold')).pack()
        for col in ALL_COLS:
            btn = tk.Button(left, text=col, wraplength=120, width=16,
                            command=lambda c=col: self._set_col('y', c))
            btn.pack(pady=1)

        self.canvas = tk.Canvas(mid, width=CANVAS_WIDTH, height=CANVAS_HEIGHT, bg='white')
        self.canvas.pack(side=tk.LEFT)
        self.canvas.bind('<ButtonPress-1>', self._on_press)
        self.canvas.bind('<B1-Motion>', self._on_drag)
        self.canvas.bind('<ButtonRelease-1>', self._on_release)
        self.canvas.bind('<ButtonPress-3>', self._exit_draw_mode)   # правая кнопка мыши выключает режим
        self.root.bind('<Control-z>', self._undo)

        bot = tk.Frame(self.root)
        bot.pack(side=tk.TOP, fill=tk.X, padx=2, pady=2)
        tk.Label(bot, text='Ось X:', font=('Arial', 9, 'bold')).pack(side=tk.LEFT)
        for col in ALL_COLS:
            btn = tk.Button(bot, text=col, command=lambda c=col: self._set_col('x', c))
            btn.pack(side=tk.LEFT, padx=1)

    def _set_col(self, axis, col):
        if axis == 'x':
            self.x_col = col
        else:
            self.y_col = col
        self._exit_draw_mode()
        self._update_chart()

    def _update_chart(self):
        self._chart_img = render_chart(self.x_col, self.y_col, self.cmap_var.get())
        self._strokes = []
        self._current_stroke = []
        self._redraw_canvas()

    def _redraw_canvas(self):
        # Накладываем все завершённые штрихи на копию графика и показываем на холсте
        composite = self._chart_img.copy()
        draw = ImageDraw.Draw(composite)
        for stroke_color, stroke_size, points in self._strokes:
            for (x, y) in points:
                half = stroke_size // 2
                draw.rectangle([x - half, y - half, x + half, y + half], fill=stroke_color)

        self._tk_img = ImageTk.PhotoImage(composite)
        self.canvas.delete('chart_layer')
        self.canvas.create_image(0, 0, anchor='nw', image=self._tk_img, tags='chart_layer')

    def _toggle_draw(self):
        if self.draw_mode:
            self._exit_draw_mode()
        else:
            self._enter_draw_mode()

    def _enter_draw_mode(self):
        self.draw_mode = True
        self.draw_btn.config(relief=tk.SUNKEN)  # кнопка визуально вдавливается
        self.canvas.config(cursor='pencil')

    def _exit_draw_mode(self, event=None):
        if not self.draw_mode:
            return
        self.draw_mode = False
        self.draw_btn.config(relief=tk.RAISED)
        self.canvas.config(cursor='')
        if self._current_stroke:
            self._strokes.append((self.pen_color, self.pen_thickness.get(), self._current_stroke))
            self._current_stroke = []
            self._redraw_canvas()

    def _pick_color(self):
        result = colorchooser.askcolor(color=self.pen_color, title='Выбор цвета')
        if result and result[1]:
            self.pen_color = result[1]
            self.color_btn.config(bg=self.pen_color)

    def _on_press(self, event):
        if not self.draw_mode:
            return
        self._current_stroke = []
        self._draw_point(event.x, event.y)

    def _on_drag(self, event):
        if not self.draw_mode:
            return
        self._draw_point(event.x, event.y)

    def _on_release(self, event):
        if not self.draw_mode:
            return
        if self._current_stroke:
            self._strokes.append((self.pen_color, self.pen_thickness.get(), self._current_stroke))
            self._current_stroke = []
            self._redraw_canvas()

    def _draw_point(self, x, y):
        # Рисуем только внутри холста
        if not (0 <= x < CANVAS_WIDTH and 0 <= y < CANVAS_HEIGHT):
            return
        size = self.pen_thickness.get()
        half = size // 2
        self._current_stroke.append((x, y))
        # Мгновенная визуальная обратная связь — рисуем прямо на холсте
        self.canvas.create_rectangle(
            x - half, y - half, x + half, y + half,
            fill=self.pen_color, outline='', tags='draw_preview'
        )

    def _undo(self, event=None):
        # Ctrl+Z не работает в процессе рисования штриха
        if self._current_stroke:
            return
        if self._strokes:
            self._strokes.pop()
            self._redraw_canvas()


    def _save(self):
        # Собираем итоговое изображение: график + все штрихи
        composite = self._chart_img.copy()
        draw = ImageDraw.Draw(composite)
        for stroke_color, stroke_size, points in self._strokes:
            for (x, y) in points:
                half = stroke_size // 2
                draw.rectangle([x - half, y - half, x + half, y + half], fill=stroke_color)
        now = datetime.now()
        fname = f"graph{now.hour:02d}_{now.minute:02d}_{now.second:02d}.png"
        composite.save(fname)
        print(f'Сохранено: {fname}')


if __name__ == '__main__':
    root = tk.Tk()
    app = DrawApp(root)
    root.mainloop()
