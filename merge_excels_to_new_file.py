#
#    指定フォルダ内の Excel を読み込み、
#    新規 Excel にファイル名順でタブ追加してまとめる。
#
import os
import openpyxl
from openpyxl import Workbook

def merge_excels_to_new_file(input_dir, output_file_name):
    output_file = os.path.join(input_dir, output_file_name)

    # 新規ブック作成
    wb_new = Workbook()
    wb_new.remove(wb_new.active)

    # フォルダ内の Excel ファイル一覧
    files = sorted([
        f for f in os.listdir(input_dir)
        if f.lower().endswith(".xlsx")
    ])

    for file in files:
        file_path = os.path.join(input_dir, file)

        # 元ファイル読み込み（書式保持）
        wb_src = openpyxl.load_workbook(file_path)

        # 1タブ目だけ処理
        ws_src = wb_src.worksheets[0]

        # 新規タブ名（拡張子除去）
        tab_name = os.path.splitext(file)[0]
        ws_new = wb_new.create_sheet(title=tab_name)

        # 行高さコピー
        for r in range(1, ws_src.max_row + 1):
            ws_new.row_dimensions[r].height = ws_src.row_dimensions[r].height

        # 列幅コピー
        for c in ws_src.column_dimensions:
            ws_new.column_dimensions[c].width = ws_src.column_dimensions[c].width

        # セル内容＋書式コピー
        for row in ws_src.iter_rows():
            for cell in row:
                new_cell = ws_new.cell(row=cell.row, column=cell.column, value=cell.value)

                if cell.has_style:
                    new_cell.font = cell.font
                    new_cell.fill = cell.fill
                    new_cell.border = cell.border
                    new_cell.alignment = cell.alignment
                    new_cell.number_format = cell.number_format

        # 結合セルコピー
        for merged in ws_src.merged_cells.ranges:
            ws_new.merge_cells(str(merged))

    # 保存
    wb_new.save(output_file)
