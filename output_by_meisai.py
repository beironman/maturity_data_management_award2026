#
# 支社・営業所別明細出力
#
# 支社・営業所別明細の項目名
MEISAI_ITEM_ROW = [
    "社員番号",
    "氏名",
    "契約日",
    ...
]
def output_by_meisai(output_file, output_dir):

    import pandas as pd
    import os

    # 項目行
    item_row = [
        # ここに項目名を記述
        "社員番号",
        "氏名","ﾌﾘｶﾞﾅ","生年月日","所属","入社年月日","退職年月日","社保加入区分","雇用保険区分","所属","社員","役職","配属","勤務年数","年齢","ポイント","目標P","達成率","A",
        "満期","契約者名","V","W","証券","種目","社員番号","所属","担当者","契約年数","契約期間","支払方法","月額","年額","計上","ポイント","実績表","落ち"
    ]

    # CSV 読み込み（項目行なし）
    #df = pd.read_csv(output_file, header=None, encoding='utf-8')
    df = pd.read_csv(output_file, header=None, encoding='cp932')

    # M列（配属 12）→ A列（社員番号 0）の順で安定ソート
    df = df.sort_values(
        by=[12, 0],
        kind="stable"
    )

    current_dept = None
    current_emp = None

    # 配属単位のAI列合計
    sum_ai = 0

    output_rows = []
    error_rows = []

    for _, row in df.iterrows():

        dept = str(row[12]).strip()
        emp = str(row[0]).strip()

        # AI列（34）を数値化
        val = pd.to_numeric(row[34], errors='coerce')
        ai_val = 0 if pd.isna(val) else val

        # 配属名チェック
        # 数字2桁で始まらない場合はエラー
        if not (len(dept) >= 2 and dept[:2].isdigit()):
            error_rows.append(row.tolist())
            continue

        # 初回設定
        if current_dept is None:

            current_dept = dept
            current_emp = emp
            sum_ai = ai_val

            # 項目行
            output_rows.append(item_row.copy())

            # 明細行
            output_rows.append(row.tolist())

            continue

        # 配属が変わった場合
        if dept != current_dept:

            # 合計行を作成
            total_row = [None] * len(row)
            total_row[34] = sum_ai
            output_rows.append(total_row)

            # 前の配属をCSV出力
            filename = os.path.join(
                output_dir,
                f"{current_dept}M.csv"
            )

            pd.DataFrame(output_rows).to_csv(
                filename,
                index=False,
                header=False,
                encoding='cp932',
                errors='replace'
            )

            # 新しい配属の開始
            current_dept = dept
            current_emp = emp
            sum_ai = ai_val

            output_rows = []

            # 項目行
            output_rows.append(item_row.copy())

            # 明細行
            output_rows.append(row.tolist())

            continue

        # 社員番号が変わった場合
        if emp != current_emp:

            # 項目行を追加
            output_rows.append(item_row.copy())

            current_emp = emp

        # AI列を配属単位で加算
        sum_ai += ai_val

        # 明細行をそのまま追加
        output_rows.append(row.tolist())

    # 最後の配属
    if current_dept is not None:

        # 合計行を作成
        total_row = [None] * len(df.columns)
        total_row[34] = sum_ai
        output_rows.append(total_row)

        # 最後の配属をCSV出力
        filename = os.path.join(
            output_dir,
            f"{current_dept}M.csv"
        )

        pd.DataFrame(output_rows).to_csv(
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