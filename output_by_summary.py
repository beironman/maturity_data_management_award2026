#
# 支社・営業所別集計出力
#
def output_by_summary(output_file, output_dir):

    import pandas as pd
    import os

    # CSV 読み込み（項目行なし）
    df = pd.read_csv(output_file, header=None, encoding='utf-8')

    # M列（配属 12）→ A列（社員番号 0）の順で安定ソート
    df = df.sort_values(by=[12, 0], kind="stable")

    current_dept = None
    current_emp = None
    sum_ai = 0
    last_row = None
    summary_rows = []
    error_rows = []

    for _, row in df.iterrows():
        dept = str(row[12]).strip()
        emp = str(row[0]).strip()
        #ai_val = row[34]   # ★ AI列（ポイント 34）を集計
        val = pd.to_numeric(row[34], errors='coerce')
        ai_val = 0 if pd.isna(val) else val

        # 配属名チェック（数字2桁で始まらない場合はエラー）
        if not (len(dept) >= 2 and dept[:2].isdigit()):
            error_rows.append(row.tolist())
            continue

        # 初回設定
        if current_dept is None:
            current_dept = dept
            current_emp = emp
            sum_ai = ai_val
            last_row = row.tolist()
            continue

        # 配属が変わったら出力
        if dept != current_dept:
            # 直前の社員の最後の明細行を出力用に加工
            last_row[15] = sum_ai   # ★ P列（ポイント 15）に合計値を書き込む
            summary_rows.append(last_row)

            # ファイル出力
            filename = os.path.join(output_dir, f"{current_dept}S.csv")
            #pd.DataFrame(summary_rows).to_csv(filename, index=False, header=False, encoding='utf-8')
            pd.DataFrame(summary_rows).to_csv(filename, index=False, header=False, encoding='cp932', errors='replace')

            # 初期化
            summary_rows = []
            current_dept = dept
            current_emp = emp
            sum_ai = ai_val
            last_row = row.tolist()
            continue

        # 社員番号が変わったら、直前の社員の最後の明細行を出力
        if emp != current_emp:
            last_row[15] = sum_ai   # ★ P列へ合計値
            summary_rows.append(last_row)

            current_emp = emp
            sum_ai = ai_val
            last_row = row.tolist()
            continue

        # 同じ社員番号 → AI列を加算
        sum_ai += ai_val
        last_row = row.tolist()

    # 最後の社員の集計行
    last_row[15] = sum_ai
    summary_rows.append(last_row)

    # 最後の配属の出力
    filename = os.path.join(output_dir, f"{current_dept}S.csv")
    #pd.DataFrame(summary_rows).to_csv(filename, index=False, header=False, encoding='utf-8')
    pd.DataFrame(summary_rows).to_csv(filename, index=False, header=False, encoding='cp932', errors='replace')

    # エラー行の出力
    if error_rows:
        filename = os.path.join(output_dir, "error_department_summary.csv")
        #pd.DataFrame(error_rows).to_csv(filename, index=False, header=False, encoding='utf-8')
        pd.DataFrame(error_rows).to_csv(filename, index=False, header=False, encoding='cp932', errors='replace')
