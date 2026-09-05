#
# 支社・営業所別明細出力
#
def output_by_meisai(output_file, output_dir):

    import pandas as pd
    import os

    item_row = [
        "社員番号",
        "氏名",
        "氏名",
        "氏名",
        "氏名",
        "氏名",
        "氏名",
        "氏名",
        "氏名",
        "氏名",
        "氏名",
        "氏名",
        "氏名",
    ]

    # CSV 読み込み（項目行なし）
    df = pd.read_csv(output_file, header=None, encoding='utf-8')

    # M列（index 12）→ A列（index 0）の順で安定ソート
    df = df.sort_values(by=[12, 0], kind="stable")

    error_rows = []

    # 配属名チェック
    valid_rows = []

    for _, row in df.iterrows():
        dept = str(row[12]).strip()

        if not (len(dept) >= 2 and dept[:2].isdigit()):
            error_rows.append(row.tolist())
            continue

        valid_rows.append(row.tolist())

    # 有効な明細をDataFrame化
    valid_df = pd.DataFrame(valid_rows)

    # 配属単位でCSV出力
    for dept, group in valid_df.groupby(12, sort=False):
        filename = os.path.join(output_dir, f"{dept}M.csv")

        group.to_csv(
            filename,
            index=False,
            header=False,
            encoding='cp932',
            errors='replace'
        )

    # エラー行の出力
    if error_rows:
        filename = os.path.join(
            output_dir,
            "error_department_meisai.csv"
        )

        pd.DataFrame(error_rows).to_csv(
            filename,
            index=False,
            header=False,
            encoding='cp932',
            errors='replace'
        )
