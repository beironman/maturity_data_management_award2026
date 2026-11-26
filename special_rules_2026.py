# ============================================================
# R8キャンペーン限定補正
# 人事データ未反映事項の手補正を行う。
# 通常ロジックには組み込まない。
# ============================================================
def apply_special_rules_2026(ws):

    # 社員番号 : (入社年月日, 勤続年数)
    corrections = {
        1220: ("2026-04-01", "0年8カ月"),   # 齋藤　真
    }

    row = 5
    while ws[f"A{row}"].value is not None:

        emp_no = ws[f"A{row}"].value

        if emp_no in corrections:

            join_date, years = corrections[emp_no]

            ws[f"D{row}"] = join_date   # 入社年月日
            ws[f"E{row}"] = years       # 勤続年数

        row += 1