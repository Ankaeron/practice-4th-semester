import io
import tkinter as tk
from tkinter import ttk
from datetime import datetime

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image, ImageTk

import dataset

MARKER = '*'  # маркер стиль #7, рекурсивная сумма ID = 7

CANVAS_WIDTH = 800
CANVAS_HEIGHT = 500

CMAPS = [
    'viridis', 'plasma', 'inferno', 'magma', 'cividis', 'Greys', 'Purples',
    'Blues', 'Greens', 'Oranges', 'Reds', 'YlOrBr', 'YlOrRd', 'OrRd',
    'PuRd', 'RdPu', 'BuPu', 'GnBu', 'PuBu', 'YlGnBu', 'PuBuGn', 'BuGn',
    'YlGn', 'binary', 'gist_yarg', 'spring', 'summer', 'autumn', 'winter',
]
DEFAULT_CMAP = 'plasma'  # буква Б


def get_colors(cmap_name, count):
    cmap = plt.get_cmap(cmap_name)
    colors = []
    for i in range(count):
        colors.append(cmap(i / max(count - 1, 1)))
    return colors


def render_chart(x_column, y_column, cmap_name):
    x_is_categorical = x_column in dataset.CATEGORICAL_COLS
    y_is_categorical = y_column in dataset.CATEGORICAL_COLS

    figure = plt.figure(figsize=(CANVAS_WIDTH / 100, CANVAS_HEIGHT / 100), dpi=100)
    axes = figure.add_subplot(111)
    dataframe = dataset.df

    # Гистограмма: одна и та же числовая колонка на обеих осях
    if x_column == y_column and not x_is_categorical:
        values = dataframe[x_column].dropna()
        bin_counts, bin_edges, patches = axes.hist(values, bins=10, edgecolor='black', linewidth=0.5)
        colors = get_colors(cmap_name, 10)
        for i in range(len(patches)):
            patches[i].set_facecolor(colors[i])
        axes.set_xlabel(x_column)
        axes.set_ylabel('Количество')
        axes.set_title('Гистограмма: ' + x_column)

    # Круговая диаграмма: одна и та же категориальная колонка на обеих осях
    elif x_column == y_column and x_is_categorical:
        counts = dataframe[x_column].value_counts()
        colors = get_colors(cmap_name, len(counts))
        total = sum(counts.values)

        def show_count(percent):
            return str(int(round(percent * total / 100)))

        axes.pie(counts.values, labels=counts.index, colors=colors, autopct=show_count)
        axes.set_title('Круговая диаграмма: ' + x_column)

    # Столбчатая диаграмма: X категориальная, Y числовая
    elif x_is_categorical and not y_is_categorical:
        counts = dataframe[x_column].value_counts()
        colors = get_colors(cmap_name, len(counts))
        labels = [str(category) for category in counts.index]
        axes.bar(labels, counts.values, color=colors)
        axes.set_xlabel(x_column)
        axes.set_ylabel('Количество')
        axes.set_title('Столбчатая диаграмма: ' + x_column)
        axes.tick_params(axis='x', rotation=45)

    # Коробочная диаграмма: X числовая, Y категориальная
    elif not x_is_categorical and y_is_categorical:
        categories = sorted(dataframe[y_column].dropna().unique())
        data = []
        labels = []
        for category in categories:
            values = dataframe.loc[dataframe[y_column] == category, x_column].dropna().values
            if len(values) > 0:
                data.append(values)
                labels.append(str(category))
        colors = get_colors(cmap_name, len(data))
        if len(data) > 0:
            try:
                boxplot = axes.boxplot(data, patch_artist=True, tick_labels=labels)
            except TypeError:
                boxplot = axes.boxplot(data, patch_artist=True, labels=labels)
            for i in range(len(boxplot['boxes'])):
                boxplot['boxes'][i].set_facecolor(colors[i])
        axes.set_xlabel(y_column)
        axes.set_ylabel(x_column)
        axes.set_title('Коробочная диаграмма: ' + x_column + ' по ' + y_column)
        axes.tick_params(axis='x', rotation=45)

    # Точечная диаграмма: все остальные случаи
    else:
        x_values = dataframe[x_column]
        y_values = dataframe[y_column]

        if x_is_categorical:
            x_encoded = dataframe[x_column].astype('category')
            x_values = x_encoded.cat.codes
            axes.set_xticks(range(len(x_encoded.cat.categories)))
            axes.set_xticklabels(x_encoded.cat.categories, rotation=45, ha='right')

        if y_is_categorical:
            y_encoded = dataframe[y_column].astype('category')
            y_values = y_encoded.cat.codes
            axes.set_yticks(range(len(y_encoded.cat.categories)))
            axes.set_yticklabels(y_encoded.cat.categories)

        mask = x_values.notna() & y_values.notna()
        cmap = plt.get_cmap(cmap_name)
        axes.scatter(x_values[mask], y_values[mask], marker=MARKER, s=40, alpha=0.6, color=cmap(0.6))
        axes.set_xlabel(x_column)
        axes.set_ylabel(y_column)
        axes.set_title(y_column + ' vs ' + x_column)

    figure.tight_layout()
    buffer = io.BytesIO()
    figure.savefig(buffer, format='png', dpi=100)
    plt.close(figure)
    buffer.seek(0)
    return Image.open(buffer).copy()


ALL_COLS = dataset.CATEGORICAL_COLS + dataset.NUMERIC_COLS


class VisualApp:
    def __init__(self, root):
        self.root = root
        self.root.title('Задание 3 — Улучшенная визуализация')

        self.x_column = dataset.NUMERIC_COLS[0]
        self.y_column = dataset.NUMERIC_COLS[1]
        self.cmap_var = tk.StringVar(value=DEFAULT_CMAP)

        self.build_ui()
        self.update_chart()

    def build_ui(self):
        # Верхняя панель: цветовая схема и кнопка сохранить
        top_frame = tk.Frame(self.root)
        top_frame.pack(side=tk.TOP, fill=tk.X, padx=4, pady=4)

        tk.Label(top_frame, text='Цветовая схема:').pack(side=tk.LEFT)
        combobox = ttk.Combobox(top_frame, textvariable=self.cmap_var, values=CMAPS, width=14, state='readonly')
        combobox.pack(side=tk.LEFT, padx=4)
        combobox.bind('<<ComboboxSelected>>', lambda e: self.update_chart())

        tk.Button(top_frame, text='Сохранить', command=self.save).pack(side=tk.RIGHT)

        # Средняя часть: кнопки Y слева, холст по центру
        middle_frame = tk.Frame(self.root)
        middle_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        left_frame = tk.Frame(middle_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=2)
        tk.Label(left_frame, text='Ось Y', font=('Arial', 9, 'bold')).pack()
        for column in ALL_COLS:
            button = tk.Button(left_frame, text=column, wraplength=120, width=16,
                               command=lambda c=column: self.set_y(c))
            button.pack(pady=1)

        self.canvas = tk.Canvas(middle_frame, width=CANVAS_WIDTH, height=CANVAS_HEIGHT, bg='white')
        self.canvas.pack(side=tk.LEFT)

        # Нижняя панель: кнопки X
        bottom_frame = tk.Frame(self.root)
        bottom_frame.pack(side=tk.TOP, fill=tk.X, padx=2, pady=2)
        tk.Label(bottom_frame, text='Ось X:', font=('Arial', 9, 'bold')).pack(side=tk.LEFT)
        for column in ALL_COLS:
            button = tk.Button(bottom_frame, text=column, command=lambda c=column: self.set_x(c))
            button.pack(side=tk.LEFT, padx=1)

    def set_x(self, column):
        self.x_column = column
        self.update_chart()

    def set_y(self, column):
        self.y_column = column
        self.update_chart()

    def update_chart(self):
        self.pil_image = render_chart(self.x_column, self.y_column, self.cmap_var.get())
        self.tk_image = ImageTk.PhotoImage(self.pil_image)
        self.canvas.delete('all')
        self.canvas.create_image(0, 0, anchor='nw', image=self.tk_image)

    def save(self):
        now = datetime.now()
        filename = f'graph{now.hour:02d}_{now.minute:02d}_{now.second:02d}.png'
        self.pil_image.save(filename)
        print(f'Сохранено: {filename}')


if __name__ == '__main__':
    root = tk.Tk()
    app = VisualApp(root)
    root.mainloop()
