# excel_utils.py
# from util.excel_utils import prepare_output_file

# ファイルを完全に作り直す場合
# prepare_output_file(output_file, output_tab, mode="recreate")

# 既存ファイルのシートだけ消して使いたい場合
# prepare_output_file(output_file, output_tab, mode="clear_sheets")

import os
from openpyxl import Workbook, load_workbook

def prepare_output_file(file_path, sheet_name, mode="recreate"):
    """
    Excelファイルを初期化するユーティリティ関数

    Parameters:
        file_path (str): 出力ファイルのパス
        sheet_name (str): 作成するシート名
        mode (str): "recreate"（ファイル削除）または "clear_sheets"（シート削除）
    """
    if mode == "recreate":
        if os.path.exists(file_path):
            os.remove(file_path)
        wb = Workbook()
        default_sheet = wb.active
        wb.remove(default_sheet)
        wb.create_sheet(title=sheet_name)
        wb.save(file_path)

    elif mode == "clear_sheets":
        if os.path.exists(file_path):
            wb = load_workbook(file_path)
            for sheet in wb.sheetnames:
                wb.remove(wb[sheet])
        else:
            wb = Workbook()
            default_sheet = wb.active
            wb.remove(default_sheet)
        wb.create_sheet(title=sheet_name)
        wb.save(file_path)

    else:
        raise ValueError("mode は 'recreate' または 'clear_sheets' を指定してください")

import pandas as pd

# EXECL CSV 出力 （タブ指定なし：初期値 = 最初のタブ）
def csv_export_data(input_file, input_tab, output_file, **kwargs):
    print("=== CSV 出力処理を開始します ===")

    # 読込
    input_tab = kwargs.get('input_tab')
    if input_tab:
        df = pd.read_excel(input_file, sheet_name=input_tab, header=None)
    else:
        df = pd.read_excel(input_file, header=None)

    df.columns = list(range(df.shape[1]))

    # I列（社員番号）でソート
    #df = df.sort_values(by=8)

    # CSV出力（UTF-8）
    df.to_csv(output_file, index=False, header=False, encoding='utf-8-sig')
