import pandas as pd
from special_rules_2026 import apply_special_rules_2026_member

def input_file_data(input_file, contract_tab, member_tab, contract_file, member_file, output_join_file, error_file, end_date):
    #
    # === 1) contract（満期管理） ===
    #
    df_contract = pd.read_excel(
        input_file,
        sheet_name=contract_tab,
        header=None
    )

    # I列 社員番号（index=8）を A列（index=0）へコピー
    df_contract[0] = df_contract[8]

    # 必要な列だけ抽出（A～T列）
    df_contract = df_contract.iloc[:, :20]

    #
    # エラーデータ格納用
    #
    error_list = []

    # ---------------------------------------------------
    # 社員番号エラー
    # ---------------------------------------------------
    emp_mask = df_contract[0].astype(str).str.match(r"^\d+")

    df_emp_error = df_contract[~emp_mask].copy()

    if not df_emp_error.empty:
        df_emp_error["ERROR"] = "社員番号不正"
        error_list.append(df_emp_error)

    # 正常データのみ残す
    df_contract = df_contract[emp_mask].copy()

    # ---------------------------------------------------
    # 満期日変換
    # ---------------------------------------------------
    df_contract[2] = pd.to_datetime(
        df_contract[2],
        errors="coerce"
    )

    # 判定日
    target_date = pd.to_datetime(end_date)

    # ---------------------------------------------------
    # 満期日エラー
    # ---------------------------------------------------
    date_error_mask = (
        df_contract[2].isna() |
        (df_contract[2] > target_date)
    )

    df_date_error = df_contract[date_error_mask].copy()

    if not df_date_error.empty:

        df_date_error["ERROR"] = ""

        # 日付不正・空欄
        df_date_error.loc[
            df_date_error[2].isna(),
            "ERROR"
        ] = "満期日未設定または日付不正"

        # 指定日以降
        df_date_error.loc[
            df_date_error[2] >= target_date,
            "ERROR"
        ] = (
            f"満期日が"
            f"{target_date.strftime('%Y-%m-%d')}"
            f"以降"
        )

        error_list.append(df_date_error)

    # 正常データのみ残す
    df_contract = df_contract[~date_error_mask].copy()

    # ---------------------------------------------------
    # エラーファイル出力
    # ---------------------------------------------------
    if error_list:

        df_error = pd.concat(
            error_list,
            ignore_index=True
        )

        df_error.to_csv(
            error_file,
            index=False,
            encoding="utf-8-sig"
        )

    # ---------------------------------------------------
    # CSV出力用に日付文字列へ変換
    # ---------------------------------------------------
    df_contract[2] = df_contract[2].dt.strftime(
        "%Y-%m-%d"
    )

    # 社員番号を文字列化
    df_contract[0] = df_contract[0].astype(str)

    # ソート
    df_contract = df_contract.sort_values(
        by=0,
        na_position="last"
    )

    # 正常データ出力
    df_contract.to_csv(contract_file, index=False, header=False, encoding="utf-8-sig")

    #
    # === 2) member（社員マスタ） ===
    #
    df_member = pd.read_excel(input_file, sheet_name=member_tab, header=None)
    start_date = pd.to_datetime(end_date) - pd.DateOffset(years=1)

    # 必要な列だけ抽出（最初の18列 1-18を取得）
    df_member = df_member.iloc[:, :18]

    # A列（index=0）が社員番号 → 項目行除去
    df_member = df_member[df_member[0].astype(str).str.match(r"^\d+")]

    # D 生年月日/F 入社年月日/G 退職年月日（index=3,5,6）を日付変換 4は除外
    for col in [3, 5, 6]:
        df_member[col] = pd.to_datetime(df_member[col], errors='coerce').dt.strftime('%Y-%m-%d')

    # === ★ G列フィルタ（今回の本題） ===
    start_date = pd.to_datetime(end_date) - pd.DateOffset(years=1)

    # G列を datetime に戻す（フィルタ用）
    g_dt = pd.to_datetime(df_member[6], errors='coerce')

    # 条件：
    # ・G列が空欄 → 残す
    # ・G列が start_date より後 → 残す
    df_member = df_member[g_dt.isna() | (g_dt > start_date)]

    # 2026年度限定補正
    apply_special_rules_2026_member(df_member)

    # 社員番号（index=0）を文字列に統一
    df_member[0] = df_member[0].astype(str)

    # ソート
    df_member = df_member.sort_values(by=0, na_position='last')

    # CSV 出力
    df_member.to_csv(member_file, index=False, header=False, encoding='utf-8-sig')
    # df_member.to_csv(member_file, index=False, header=False, encoding='cp932', errors='replace')

    # === 3) join（社員番号＝index=0） ===
    df_join = df_member.merge(df_contract, on=0, how="left")

    # === 4) join 結果を CSV 出力 ===
    df_join.to_csv(output_join_file, index=False, header=False, encoding='utf-8-sig')
    # df_join.to_csv(output_join_file, index=False, header=False, encoding='cp932', errors='replace')

    return df_join
