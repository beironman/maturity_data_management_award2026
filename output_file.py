#
# 満期管理と社員マスタとの結合　【I列=8 顧客コード, C列=2 日付】
#
from openpyxl import load_workbook, Workbook
from datetime import datetime
from utils.excel_utils import prepare_output_file
from utils.date_utils import calculate_start_date
import os

def output_file_data(input_file, output_file, input_tab, output_tab, member_tab, sort_key, count_col, end_date):
    print("=== 複製処理を開始します ===")

    # 満期管理ファイル読み込み（数式ではなく値を取得）
    wb_input = load_workbook(input_file, data_only=True)
    ws_input = wb_input[input_tab]

    # ヘッダー行（1〜3行目）を取得
    headers = [
        [cell if cell is not None else "" for cell in row]
        for row in ws_input.iter_rows(min_row=1, max_row=3, values_only=True)
    ]

    # 指定日から期間を計算（1年前翌日〜指定日まで）
    print("=== 複製処理を開始します ===")

    # end_date から start_date を算出
    if isinstance(end_date, str):
        end_date = datetime.strptime(end_date, "%Y/%m/%d")
    start_date = calculate_start_date(end_date)

    print(f"抽出期間：{start_date.strftime('%Y/%m/%d')} ～ {end_date.strftime('%Y/%m/%d')}")
    data = []
    row_count = 0

    for row in ws_input.iter_rows(min_row=4, values_only=True):
        if row[count_col] is None or row[2] is None:
            continue

        # C列の日付を解析（複数形式対応）
        row_date = None
        if isinstance(row[2], datetime):
            row_date = row[2]
        else:
            for fmt in ("%Y.%m.%d", "%Y/%m/%d", "%Y-%m-%d"):
                try:
                    row_date = datetime.strptime(str(row[2]).strip(), fmt)
                    break
                except:
                    pass

        if not row_date:
            continue

        if isinstance(row_date, str):
            try:
                row_date = datetime.strptime(row_date, "%Y/%m/%d")
            except ValueError:
                print(f"日付形式エラー: {row_date}")
                continue  # スキップして次の行へ

        # 日付が期間外ならスキップ
        if not (start_date <= row_date <= end_date):
            continue

        # 有効データとして追加
        row = [cell if cell is not None else "" for cell in row]

        # T列が "落ち" の場合、R列に 0 をセット
        if len(row) > 19 and str(row[19]).strip() == "落ち":
            if len(row) <= 17:
                row += [""] * (18 - len(row))  # R列まで拡張
            row[17] = 0  # R列に0をセット
        
        data.append(row)
        row_count += 1

    print(f"抽出件数：{row_count} 件")

    # 社員マスタ読み込み（別関数にしてもOK）
    wb_master = load_workbook(input_file, data_only=True)
    ws_master = wb_input[member_tab]
    customer_master = [row for row in ws_master.iter_rows(min_row=4, values_only=True)]

    # 未購入顧客の追加
    new_rows = append_unmatched_customers(data, customer_master, end_date)

    # 既存データに追加
    data.extend(new_rows)

    # 出力ファイルを完全に作り直す場合
    prepare_output_file(output_file, output_tab, mode="recreate")

    # I列でソート（社員番号）
    sorted_data = sorted(data, key=lambda x: str(x[sort_key]))

    # 出力ブックを開く
    wb_output = load_workbook(output_file)
    ws_output = wb_output[output_tab]

    # ヘッダー3行
    for header_row in headers:
        ws_output.append(header_row)

    # ソート済みデータ
    for row in sorted_data:
        ws_output.append(row)

    # 保存
    wb_output.save(output_file)
    print(f"出力完了：{output_file}")
    print("=== 複製処理が完了しました ===")

def append_unmatched_customers(sales_data, customer_master, end_date):
    purchased_codes = set(row[8] for row in sales_data if row[8])

    # end_date から start_date を算出
    if isinstance(end_date, str):
        end_date = datetime.strptime(end_date, "%Y/%m/%d")
    start_date = calculate_start_date(end_date)

    new_rows = []
    for row in customer_master:
        code = row[0]

        # 社員番号が1000未満ならスキップ
        #if not isinstance(code, int) or code < 1000:
        #    continue
        code_str = row[0]  # 元の社員番号（文字列）
        try:
            if int(code_str) < 1000:
                continue
        except:
            continue
    
        # 既に購入履歴がある顧客（社員）を除外
        if code in purchased_codes:
            continue

        # G列 社会保険チェック
        #if len(row) > 6 and str(row[6]).strip() == "未加入":
        #    continue

        # F列　退職年月日チェック
        raw_date = row[5]  
        retirement_date = None
        if isinstance(raw_date, datetime):
            retirement_date = raw_date
        else:
            for fmt in ("%Y.%m.%d", "%Y/%m/%d", "%Y-%m-%d"):
                try:
                    retirement_date = datetime.strptime(str(raw_date).strip(), fmt)
                    break
                except:
                    pass

        if retirement_date and retirement_date < start_date:
            continue

        if not isinstance(row, (list, tuple)):
            print(f"⚠️ rowの型が不正: {type(row)} → {row}")
            continue  # スキップ

        if len(row) <= 8:
            print(f"⚠️ rowが短すぎる: {row}")
            continue

        #dt = datetime.strptime(start_date, "%Y/%m/%d")
        dt = start_date
        formatted_date = f"{dt.month}/{dt.day}"

        new_row = [""] * 26
        new_row[1]  = "未契約"           # B列 新規／未契約区分
        new_row[2]  = end_date          # C列 始期日
        new_row[8]  = row[0]            # I列 ← 職員No.
        new_row[9]  = row[2]            # J列 ← 所属
        new_row[10] = row[1]            # K列 ← 職員名
        new_row[21] = row[7]            # V列 ← 配属
        new_rows.append(new_row)
    print(f"購買データがある社員数：{len(purchased_codes)} 件")

    print(f"未購入顧客の追加件数（退職フィルター後）：{len(new_rows)} 件")
    return new_rows
