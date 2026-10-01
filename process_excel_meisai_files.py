import os
import re
from openpyxl import load_workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from datetime import datetime

def process_excel_meisai_files(target_dir: str):
    # 数字で始まり （明細）.xlsx で終わるファイルを抽出
    excel_files = sorted(
        [f for f in os.listdir(target_dir) if re.match(r"^\d+.*（明細）\.xlsx$", f)]
    )

    for filename in excel_files:
        filepath = os.path.join(target_dir, filename)
        wb = load_workbook(filepath)
        ws = wb.active

        apply_meisai_basic_settings(ws) # 基本設定
        apply_meisai_row_color(ws)      # 項目行の色付け
        apply_meisai_border(ws)         # 罫線
        apply_meisai_value_formats(ws)  # B,L,M列 書式変更
        apply_meisai_print_area(ws)     # 印刷範囲指定

        wb.save(filepath)
        print(f"{filename} を処理しました")


def apply_meisai_basic_settings(ws):
    # 行高 18.75
    for row in range(1, 550):
        ws.row_dimensions[row].height = 18.75

    # 列幅 8.38（A〜Z まで設定しておく）
    for col in ws.iter_cols(min_col=1, max_col=26):
        col_letter = col[0].column_letter
        ws.column_dimensions[col_letter].width = 8.38

    # フォント・配置（游ゴシック）
    font = Font(name="游ゴシック", size=11)
    align = Alignment(horizontal="center", vertical="center")

    for row in ws.iter_rows(min_row=1, max_row=550, min_col=1, max_col=26):
        for cell in row:
            cell.font = font
            cell.alignment = align

def apply_meisai_row_color(ws):
    fill_manki = PatternFill("solid", fgColor="CCFFFF")

    row = 1
    while True:
        b_val = ws[f"B{row}"].value

        # ★ B列が null になったら終了
        if b_val is None:
            break

        if b_val == "満期":
            for col in range(2, 18):  # B(2)〜Q(17)
                cell = ws.cell(row=row, column=col)
                cell.fill = fill_manki

        row += 1

def apply_meisai_border(ws):
    border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )

    row = 1
    while True:
        b_val = ws[f"B{row}"].value

        # ★ B列が null になったら終了
        if b_val is None:
            break

        for col in range(2, 18):  # B〜Q
            cell = ws.cell(row=row, column=col)
            cell.border = border

        row += 1

def apply_meisai_value_formats(ws):
    row = 1
    while True:
        b_val = ws[f"B{row}"].value

        # ★ B列が null → 明細終了
        if b_val is None:
            break

        # --- B列：日付を MM/DD 表示 ---
        cell_b = ws[f"B{row}"]

        # 文字列の場合 → datetime に変換
        if isinstance(b_val, str):
            try:
                # YYYY-MM-DD / YYYY/MM/DD / MM/DD などを吸収
                b_dt = datetime.fromisoformat(b_val.replace("/", "-"))
                cell_b.value = b_dt
            except:
                pass  # 変換できない場合はそのまま

        # Excel の日付形式にする
        cell_b.number_format = "MM/DD"

        # --- L列：金額（3桁カンマ区切り・右寄せ） ---
        cell_l = ws[f"L{row}"]
        cell_l.number_format = "#,##0"
        #cell_l.alignment = Alignment(horizontal="right")

        # --- M列：金額（3桁カンマ区切り・右寄せ） ---
        cell_m = ws[f"M{row}"]
        cell_m.number_format = "#,##0"
        #cell_m.alignment = Alignment(horizontal="right")

        row += 1

def apply_meisai_print_area(ws):
    # 明細行の最終行を取得（B列が null になるまで）
    row = 1
    while True:
        if ws[f"B{row}"].value is None:
            break
        row += 1

    last_row = row - 1  # 明細の最終行

    # 印刷範囲を設定
    ws.page_setup.print_area = f"B1:Q{last_row}"
