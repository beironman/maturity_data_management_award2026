import os
import re
from datetime import datetime
from openpyxl import load_workbook
from openpyxl.worksheet.pagebreak import Break
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from special_rules_2026 import apply_special_rules_2026_bonus

def process_excel_summary_files_bonus(target_dir: str):
    # 数字で始まる Excel ファイルを抽出
    excel_files = sorted(
        [f for f in os.listdir(target_dir) if re.match(r"^\d+.*（精査中）\.xlsx$", f)]
    )

    for filename in excel_files:
        filepath = os.path.join(target_dir, filename)
        wb = load_workbook(filepath)
        ws = wb.active

        # 基本設定
        apply_basic_settings(ws)

        # セル色設定
        apply_color_settings(ws)

        # 罫線設定
        last_row = apply_border_settings(ws)

        # 太字設定
        apply_bold_settings(ws)

        # ヘッダ＆フッタ補正
        apply_alignment_corrections(ws, last_row)

        # H1 & I列 補正
        apply_extra_corrections(ws, last_row)

        # 行単位判定
        apply_row_color_rules(ws)

        # 印刷設定
        apply_print_settings(ws, last_row)

        # 改ページ設定
        apply_page_breaks(ws)

        # 2026年度限定補正
        apply_special_rules_2026_bonus(ws)

        wb.save(filepath)
        print(f"{filename} を処理しました")

# 基本設定
def apply_basic_settings(ws):
    # 列幅 19.38
    for col in ["A","B","C","D","E","F","G","H","I"]:
        ws.column_dimensions[col].width = 19.38

    # 行高 30
    for row in range(1, 500):  # 適度に広め
        ws.row_dimensions[row].height = 30

    # フォント・配置
    font = Font(name="游ゴシック", size=15)
    align = Alignment(horizontal="center", vertical="center")

    for row in ws.iter_rows(min_row=1, max_row=500, min_col=1, max_col=9):
        for cell in row:
            cell.font = font
            cell.alignment = align

# 太字設定
def apply_bold_settings(ws):
    # 1,2,4,5,6 行を太字
    # for r in [1, 2, 4, 5, 6]:
    for r in [1, 2, 4]:
        for cell in ws[r]:
            cell.font = cell.font.copy(bold=True)

    # B列を太字（B6除く）
    for row in range(1, 500):
        # if row == 6:
        if row == 4:
            continue
        ws[f"B{row}"].font = ws[f"B{row}"].font.copy(bold=True)

# セル色設定
def apply_color_settings(ws):
    # 1行
    ws["E1"].fill = PatternFill("solid", fgColor="FF0000")
    ws["F1"].fill = PatternFill("solid", fgColor="FFFF00")
    ws["G1"].fill = PatternFill("solid", fgColor="C6E0B4")
    ws["H1"].fill = PatternFill("solid", fgColor="FFCC99")
    ws["I1"].fill = PatternFill("solid", fgColor="FFCCFF")

    # 2行
    ws["F2"].fill = PatternFill("solid", fgColor="FFE699")
    ws["G2"].fill = PatternFill("solid", fgColor="E2EFDA")
    ws["H2"].fill = PatternFill("solid", fgColor="F8CBAD")
    ws["I2"].fill = PatternFill("solid", fgColor="E4DFEC")

    # 4行
    for col in ["A","B","C","D","E","F","G","H","I"]:
        # ws[f"{col}6"].fill = PatternFill("solid", fgColor="CCFFFF")
        ws[f"{col}4"].fill = PatternFill("solid", fgColor="CCFFFF")

# ヘッダ＆フッタ補正
def apply_alignment_corrections(ws, last_border_row):
    # 左寄せ
    left_align = Alignment(horizontal="left", vertical="center")

    # A2:D2 → 18P + 左寄せ
    font18 = Font(name="游ゴシック", size=22, bold=True)
    for cell in ws["A1":"D2"][0]:
        cell.font = font18
        cell.alignment = left_align

    # A3:D3 左寄せ
    for cell in ws["A3":"D3"][0]:
        cell.alignment = left_align

    # A4:D4 左寄せ
    # for cell in ws["A4":"D4"][0]:
    #     cell.alignment = left_align

    # 罫線終了行の次の行から左寄せ
    start_row = last_border_row + 2
    for row in ws.iter_rows(min_row=start_row, max_row=start_row+100, min_col=1, max_col=9):
        for cell in row:
            cell.alignment = left_align

    # B列は左寄せ（B6除く）
    for row in range(1, 500):
        # if row == 6:
        if row == 4:
            continue
        ws[f"B{row}"].alignment = left_align

# 罫線設定
def apply_border_settings(ws):
    border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin")
    )
    # A1:C1 外枠二重罫線
    double = Side(style="double")
    ws["A1"].border = Border(left=double, top=double, bottom=double)
    ws["B1"].border = Border(top=double, bottom=double)
    ws["C1"].border = Border(right=double, top=double, bottom=double)

    # row = 6
    row = 4
    while True:
        cell_value = ws[f"A{row}"].value
        if cell_value is None:
            break

        for col in ["A","B","C","D","E","F","G","H","I"]:
            ws[f"{col}{row}"].border = border

        row += 1
    return row - 1  # 最終行を返す

# H1 & I列 補正
def apply_extra_corrections(ws, last_border_row):
    # H1 フォントサイズ 12P
    ws["H1"].font = ws["H1"].font.copy(size=12)

    # I列 I7 以降、A列が null になるまで % 表示（null 行も含む）
    row = 7
    while True:
        cell = ws[f"I{row}"]
        cell.number_format = "0%"   # 四捨五入の % 表示

        # ★ A列が null の行も処理してから break
        if ws[f"A{row}"].value is None:
            break

        row += 1
        
# 行単位判定
def apply_row_color_rules(ws):
    # 役職（K列）の色マップ
    role_colors = {
        "主任": "FFE699",
        "課長": "E2EFDA",
        "所長": "F8CBAD",
        "次長": "E4DFEC",
    }

    # 実績（L列）の色マップ
    result_colors = {
        0: "FF0000",
        1: "FFFF00",
        3: "FFCC99",
    }

    row = 7
    while True:
        # ★ A列が null なら処理せず終了
        if ws[f"A{row}"].value is None:
            break

        # --- K列（役職）判定：A〜I列に色付け ---
        k_val = ws[f"K{row}"].value
        if k_val in role_colors:
            fill = PatternFill("solid", fgColor=role_colors[k_val])
            for col in ["A","B","C","D","E","F","G","H","I"]:
                ws[f"{col}{row}"].fill = fill

        # --- L列（実績）判定：G列に色付け ---
        l_val = ws[f"L{row}"].value
        if l_val in result_colors:
            ws[f"G{row}"].fill = PatternFill("solid", fgColor=result_colors[l_val])

        # --- M列（勤続）判定：E列に色付け ---
        m_val = ws[f"M{row}"].value
        if m_val == 1:
            ws[f"E{row}"].fill = PatternFill("solid", fgColor="C6E0B4")

        # --- O列（社保）判定：O列に色付け ---
        o_val = ws[f"O{row}"].value
        if o_val == 0:
            ws[f"C{row}"].fill = PatternFill("solid", fgColor="FFCCFF")

        row += 1

# 印刷設定
def apply_print_settings(ws, last_row):

    # 印刷範囲
    ws.print_area = f"A1:I{last_row}"

    # 各ページ先頭に印刷
    ws.print_title_rows = "1:4"

    # A4横
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.orientation = "landscape"

    # 横1ページに収める
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0

    # フッタ
    now = datetime.now().strftime("%Y/%m/%d %H:%M")
    ws.oddFooter.center.text = "&P / &N"
    ws.oddFooter.right.text = now

# 改ページ設定
def apply_page_breaks(ws):
    BORDERS = [3000, 4000, 4500, 5000, 6000, 7000]

    row = 6   # データ開始行
    while ws[f"A{row}"].value is not None:

        current = int(ws[f"A{row}"].value)
        previous = int(ws[f"A{row-1}"].value)

        for border in BORDERS:
            if previous < border <= current:
                ws.row_breaks.append(Break(id=row - 1))
                break

        row += 1