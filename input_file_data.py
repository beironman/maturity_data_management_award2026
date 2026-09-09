import pandas as pd

def input_file_data(input_file,
                    contract_tab, member_tab,
                    contract_file, member_file,
                    output_join_file, end_date):
    #
    # === 1) contract（満期管理） ===
    #
    df_contract = pd.read_excel(input_file, sheet_name=contract_tab, header=None)

    # I列（index=8）を A列（index=0）へコピー
    df_contract[0] = df_contract[8]

    # 必要な列だけ抽出（最初の20列 1-20を取得）
    df_contract = df_contract.iloc[:, :20]

    # A列（index=0）が社員番号 → 項目行除去（数字で始まらない行を除外）
    df_contract = df_contract[df_contract[0].astype(str).str.match(r"^\d+")]

    # C列（index=2）を日付変換
    df_contract[2] = pd.to_datetime(df_contract[2], errors='coerce').dt.strftime('%Y-%m-%d')

    # 社員番号（index=0）を文字列に統一
    df_contract[0] = df_contract[0].astype(str)

    # ソート
    df_contract = df_contract.sort_values(by=0, na_position='last')

    # CSV 出力
    #df_contract.to_csv(contract_file, index=False, header=False, encoding='utf-8')
    df_contract.to_csv(contract_file, index=False, header=False, encoding='cp932', errors='replace')

    #
    # === 2) member（社員マスタ） ===
    #
    df_member = pd.read_excel(input_file, sheet_name=member_tab, header=None)
    start_date = pd.to_datetime(end_date) - pd.DateOffset(years=1)

    # J列（index=9）を E列（index=4）へコピー
    #df_member[4] = df_member[9]

    # 必要な列だけ抽出（最初の18列 1-18を取得）
    df_member = df_member.iloc[:, :18]

    # A列（index=0）が社員番号 → 項目行除去
    df_member = df_member[df_member[0].astype(str).str.match(r"^\d+")]

    # D/F/G列（index=3,5,6）を日付変換 4は除外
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

    # 社員番号（index=0）を文字列に統一
    df_member[0] = df_member[0].astype(str)

    # ソート
    df_member = df_member.sort_values(by=0, na_position='last')

    # CSV 出力
    #df_member.to_csv(member_file, index=False, header=False, encoding='utf-8')
    df_member.to_csv(member_file, index=False, header=False, encoding='cp932', errors='replace')

    # === 3) join（社員番号＝index=0） ===
    df_join = df_member.merge(df_contract, on=0, how="left")

    # === 4) join 結果を CSV 出力 ===
    #df_join.to_csv(output_join_file, index=False, header=False, encoding='utf-8')
    df_join.to_csv(output_join_file, index=False, header=False, encoding='cp932', errors='replace')

    return df_join
