
#
# 支社・営業所別集計出力
#
def output_by_summary(output_file, output_dir):

    import pandas as pd
    import os

    # CSV 読み込み（項目行なし）
    df = pd.read_csv(
        output_file,
        header=None,
        encoding='cp932'
    )

    # M列（配属 12）→ A列（社員番号 0）の順で安定ソート
    df = df.sort_values(by=[12, 0], kind="stable")

    current_dept = None
    current_emp = None

    # 社員単位のAI列合計 → P列
    sum_ai = 0

    # 配属単位のP列総合計
    sum_p = 0

    # 配属単位のQ列総合計
    sum_q = 0

    # 社員単位のQ列
    emp_q = None

    last_row = None
    summary_rows = []
    # 項目行
    item_row = [
        # ここに項目名を記述
        "社員番号",
        "氏名","ﾌﾘｶﾞﾅ","生年月日","所属","入社年月日","退職年月日","社保加入区分","雇用保険区分","所属","社員","役職","配属","勤務年数","年齢","ポイント","目標P","達成率","A",
        "満期","契約者名","V","W","証券","種目","社員番号","所属","担当者","契約年数","契約期間","支払方法","月額","年額","計上","ポイント","実績表","落ち"
    ]
    error_rows = []

    for _, row in df.iterrows():

        dept = str(row[12]).strip()
        emp = str(row[0]).strip()

        # AI列（34）を数値化
        val = pd.to_numeric(row[34], errors='coerce')
        ai_val = 0 if pd.isna(val) else val

        # Q列（16）を取得
        # 0 または空欄 → None
        val = pd.to_numeric(row[16], errors='coerce')
        q_val = None if pd.isna(val) or val == 0 else int(val)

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
            emp_q = q_val

            last_row = row.tolist()

            continue

        # 配属が変わった場合
        if dept != current_dept:

            # 直前の社員の集計行
            last_row[15] = sum_ai
            last_row[16] = emp_q
            summary_rows.append(last_row)

            # 直前の社員を配属合計へ加算
            sum_p += sum_ai

            if emp_q is not None:
                sum_q += emp_q

            # 配属総合計行
            total_row = [None] * len(df.columns)
            total_row[15] = sum_p
            total_row[16] = sum_q
            summary_rows.append(total_row)

            # 前の配属をCSV出力
            filename = os.path.join(
                output_dir,
                f"{current_dept}S.csv"
            )

            pd.DataFrame(summary_rows).to_csv(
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
            emp_q = q_val

            sum_p = 0
            sum_q = 0

            last_row = row.tolist()
            summary_rows = []
            summary_rows.append(item_row.copy())
            continue

        # 社員番号が変わった場合
        if emp != current_emp:

            # 直前の社員の集計行
            last_row[15] = sum_ai
            last_row[16] = emp_q
            summary_rows.append(last_row)

            # 直前の社員を配属合計へ加算
            sum_p += sum_ai

            if emp_q is not None:
                sum_q += emp_q

            # 新しい社員
            current_emp = emp

            sum_ai = ai_val
            emp_q = q_val

            last_row = row.tolist()

            continue

        # 同じ社員番号
        # AI列だけ加算
        sum_ai += ai_val

        # Q列は加算しない
        last_row = row.tolist()

    # 最後の社員
    if last_row is not None:

        last_row[15] = sum_ai
        last_row[16] = emp_q
        summary_rows.append(last_row)

        # 最後の社員を配属合計へ加算
        sum_p += sum_ai

        if emp_q is not None:
            sum_q += emp_q

        # 最後の配属の総合計行
        total_row = [None] * len(df.columns)
        total_row[15] = sum_p
        total_row[16] = sum_q
        summary_rows.append(total_row)

        # 最後の配属をCSV出力
        filename = os.path.join(
            output_dir,
            f"{current_dept}S.csv"
        )

        pd.DataFrame(summary_rows).to_csv(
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
            "error_department_summary.csv"
        )

        pd.DataFrame(error_rows).to_csv(
            filename,
            index=False,
            header=False,
            encoding='cp932',
            errors='replace'
        )