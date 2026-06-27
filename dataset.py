import pandas as pd
import io

df = pd.read_csv('dataset.csv', index_col=0)

CATEGORICAL_COLS = ['Country', 'Region', 'Year', 'Water Source Type', 'Water Treatment Method']
NUMERIC_COLS = [c for c in df.columns if c not in CATEGORICAL_COLS]

if __name__ == '__main__':
    out_lines = []

    def pr(text=''):
        s = str(text)
        print(s)
        out_lines.append(s)

    pr(df.shape)

    buf = io.StringIO()
    df.info(buf=buf)
    pr(buf.getvalue())

    pr(df.isnull().sum().to_string())

    pr('Колонка> среднее медиана отклонение')
    for col in NUMERIC_COLS:
        pr(f'{col}> {df[col].mean():.2f}; {df[col].median():.2f}; {df[col].std():.2f}')

    pr()
    for col in CATEGORICAL_COLS:
        pr(df[col].value_counts().to_string())
        pr()

    with open('report.txt', 'w', encoding='utf-8') as f:
        f.write('\n'.join(out_lines))
