import io
import tkinter as tk
from datetime import datetime

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image, ImageTk

import dataset

# Индивидуализация: рекурсивная сумма ID 70225702 = 7, стиль #7
MARKER = '*'

CANVAS_WIDTH = 800
CANVAS_HEIGHT = 500


def render_scatter(x_col, y_col):
    fig = plt.figure(figsize=(CANVAS_WIDTH / 100, CANVAS_HEIGHT / 100), dpi=100)
    ax = fig.add_subplot(111)
    ax.scatter(dataset.df[x_col], dataset.df[y_col], marker=MARKER, s=40, alpha=0.6)
    ax.set_xlabel(x_col)
    ax.set_ylabel(y_col)
    ax.set_title(f'{y_col} vs {x_col}')
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=100)
    plt.close(fig)
    buf.seek(0)
    return Image.open(buf).copy()


class ScatterApp:
    def __init__(self, root):
        self.root = root
        self.root.title('Задание 2 — Точечная диаграмма')

        self.x_col = dataset.NUMERIC_COLS[0]
        self.y_col = dataset.NUMERIC_COLS[1] if len(dataset.NUMERIC_COLS) > 1 else dataset.NUMERIC_COLS[0]

        self._build_ui()
        self._update_chart()

    def _build_ui(self):
        top = tk.Frame(self.root)
        top.pack(side=tk.TOP, fill=tk.X, padx=4, pady=4)
        tk.Button(top, text='Сохранить', command=self._save).pack(side=tk.RIGHT)

        mid = tk.Frame(self.root)
        mid.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        left = tk.Frame(mid)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=2)
        tk.Label(left, text='Ось Y', font=('Arial', 9, 'bold')).pack()
        for col in dataset.NUMERIC_COLS:
            btn = tk.Button(left, text=col, wraplength=120, width=16,
                            command=lambda c=col: self._set_y(c))
            btn.pack(pady=1)

        self.canvas = tk.Canvas(mid, width=CANVAS_WIDTH, height=CANVAS_HEIGHT, bg='white')
        self.canvas.pack(side=tk.LEFT)

        bot = tk.Frame(self.root)
        bot.pack(side=tk.TOP, fill=tk.X, padx=2, pady=2)
        tk.Label(bot, text='Ось X:', font=('Arial', 9, 'bold')).pack(side=tk.LEFT)
        for col in dataset.NUMERIC_COLS:
            btn = tk.Button(bot, text=col, command=lambda c=col: self._set_x(c))
            btn.pack(side=tk.LEFT, padx=1)

    def _set_x(self, col):
        self.x_col = col
        self._update_chart()

    def _set_y(self, col):
        self.y_col = col
        self._update_chart()

    def _update_chart(self):
        self._pil_img = render_scatter(self.x_col, self.y_col)
        self._tk_img = ImageTk.PhotoImage(self._pil_img)
        self.canvas.delete('all')
        self.canvas.create_image(0, 0, anchor='nw', image=self._tk_img)

    def _save(self):
        now = datetime.now()
        fname = f"graph{now.hour:02d}_{now.minute:02d}_{now.second:02d}.png"
        self._pil_img.save(fname)
        print(f'Сохранено: {fname}')


if __name__ == '__main__':
    root = tk.Tk()
    app = ScatterApp(root)
    root.mainloop()
