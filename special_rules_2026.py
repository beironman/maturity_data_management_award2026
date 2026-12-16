# ============================================================
# 2026年限定　人事データとの差異を手修正
# ============================================================
# member.csv
def apply_special_rules_2026_member(ws):
    # 社員番号 : (入社年月日,所属)
    corrections = {
        # 齋藤部長は勤続１年未満の為、システム上の目標ポイントが０
        # 入社日を加工し計算し、出力時に戻す
        # "002211": ("2005-10-01", "山形業務"),       # 鈴木　範子 
        # "002363": ("2022-12-01", "山形技術"),       # 阿部　友美
        "001220": ("2025-04-01", "山形事務"),       # 齋藤　真
        "002195": ("2004-05-26", "山形常駐"),       # 小池　伸也
        "003125": ("1993-04-19", "鶴岡常駐嘱託"),   # 丹羽　孝
    }

    for emp_no, (join_date, shozoku) in corrections.items():
        mask = (ws.iloc[:, 0] .astype(str) .str.strip() == emp_no)
        ws.loc[mask, 5] = join_date
        ws.loc[mask, 9] = shozoku

    return ws

# 07_総務（所属）
def apply_special_rules_2026_shozoku(ws):

    # 社員番号 : (入社年月日, 勤続年数)
    corrections = {
        1220: ("2026-04-01", "0年8カ月"),   # 齋藤　真
    }

    row = 7
    while ws[f"A{row}"].value is not None:

        emp_no = ws[f"A{row}"].value
        if emp_no in corrections:
            join_date, years = corrections[emp_no]
            ws[f"D{row}"] = join_date   # 入社年月日
            ws[f"E{row}"] = years       # 勤続年数

        row += 1

# 00_正社員最終版（精査中）
def apply_special_rules_2026_bonus(ws):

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

# 00_事務職_正社員（個人の部）
def apply_special_rules_2026_award(ws):

    # 社員番号 : (入社年月日, 勤続年数)
    corrections = {
        1220: ("0年8カ月"),   # 齋藤　真
    }

    row = 5
    while ws[f"B{row}"].value is not None:

        emp_no = ws[f"B{row}"].value
        if emp_no in corrections:
            years = corrections[emp_no]
            ws[f"H{row}"] = years       # 勤続年数

        row += 1