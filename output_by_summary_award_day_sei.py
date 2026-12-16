#
# 表彰部門　日勤者（正社員）
#
def output_by_summary_award_day_sei(output_file, output_dir, end_date):

    import pandas as pd
    import os

    # ============================================================
    # 設定
    # ============================================================

    end_date = pd.Timestamp(end_date)

    # end_date の1年前
    one_year_ago = end_date - pd.DateOffset(years=1)

    # CSV 読み込み（項目行なし）
    df = pd.read_csv(output_file, header=None, encoding="utf-8-sig")

    # ============================================================
    # 対象抽出（集計のために社員番号順で安定ソート）
    # 所属[9] != "機動" and "常駐"
    # 社員[10] == "正社員"
    # 役職[11] != "営業次長" and "営業課長" and "営業"
    # ============================================================
    dept = df.iloc[:, 9].astype(str).str.strip()        # 所属
    emp_type = df.iloc[:, 10].astype(str).str.strip()   # 社員
    yakushoku = df.iloc[:, 11].astype(str).str.strip()  # 役職

    df = (
        df[
            ~dept.str.contains(r"機動|常駐", na=False)
            & (emp_type == "正社員")
            # .isin() 完全一致：.contains() 部分一致
            & ~yakushoku.str.contains("営業", na=False)
            # & yakushoku.isin(["営業次長", "営業課長", "営業"])
        ]
        .sort_values(by=[0], kind="stable")
        .reset_index(drop=True)
    )

    # 項目名
    item_row = [
        "順位",
        "社員番号",
        "氏名",
        "所属",
        "取得ポイント",
        "目標P",
        "達成率",
        "勤続年数",
        "@社員",
        "@役職",
        "@実績",
        "@勤続１年未満",
        "@対象人数",
        "@社保加入",
    ]

    # ============================================================
    # ヘッダ
    # ============================================================

    def make_header(dept):

        header1 = [None] * 37
        header1[1] = "令和８年度 生・損保キャンペーン表彰（個人の部）"
        header2 = [None] * 37
        header3 = [None] * 37
        header3[0] = "日勤者(正社員)"
        header3[1] = "※ 達成率が同じ場合、入社が新しい順に順位をつけております。"
        header4 = [None] * 37

        return [
            header1,
            header2,
            header3,
            header4,
        ]

    # ============================================================
    # 日付処理
    # ============================================================

    def calc_year_month(start, end, year_unit="年"):
        """
        start ～ end の経過期間を
        「○年○ヶ月」に変換する。

        日数の端数が1日でもあれば1ヶ月に切り上げる。
        """

        if pd.isna(start):
            return None

        start = pd.Timestamp(start)

        years = end.year - start.year
        months = end.month - start.month
        days = end.day - start.day

        months_total = years * 12 + months

        if days < 0:
            months_total -= 1

            # 前月末までの日数を基準に、
            # 残った日数がある場合は1ヶ月として切り上げる
            previous_month = end - pd.DateOffset(months=1)

            if start.day <= previous_month.day:
                days = previous_month.day - start.day + end.day
            else:
                days = end.day

        # 1日でも残れば1ヶ月切上げ
        if days > 0:
            months_total += 1

        years = months_total // 12
        months = months_total % 12

        if year_unit == "歳":
            if months == 0:
                return f"{years}歳"
            return f"{years}歳{months}ヶ月"

        else:
            if months == 0:
                return f"{years}年"
            return f"{years}年{months}ヶ月"

    # ============================================================
    # エラー行
    # ============================================================

    error_rows = []

    # ============================================================
    # データを社員単位で処理
    # ============================================================

    processed_rows = []

    current_emp = None
    current_rows = []

    def process_employee(rows):

        if not rows:
            return None

        # 代表行
        result = rows[-1].copy()

        # --------------------------------------------------------
        # 社員単位のAI合計 → P
        # --------------------------------------------------------

        sum_ai = 0

        for r in rows:
            val = pd.to_numeric(r[34], errors="coerce")

            if not pd.isna(val):
                sum_ai += val

        result[15] = sum_ai

        # --------------------------------------------------------
        # Q：目標P
        # --------------------------------------------------------

        q_val = pd.to_numeric(result[16], errors="coerce")
        t_val = ""

        if pd.isna(q_val):

            employee_type = str(result[10]).strip()
            position = str(result[11]).strip()

            if position in ["所長"]:
                q_val = 10
                t_val = "所長"
            elif position in ["営業次長"]:
                q_val = 10
                t_val = "次長"
            elif position in ["営業課長"]:
                q_val = 10
                t_val = "課長"
            elif position in ["営業"]:
                q_val = 10
            elif position in ["主任"]:
                q_val = 8
                t_val = "主任"
            elif position in ["課長"]:
                q_val = 8
                t_val = "課長"
            elif position in ["次長"]:
                q_val = 8
                t_val = "次長"
            elif employee_type == "正社員":
                q_val = 6
            else:
                q_val = 4

            result[16] = q_val
        else:
            result[16] = int(q_val)

        result[19] = t_val

        # --------------------------------------------------------
        # F：入社年月日
        # D：生年月日
        # G：退職年月日
        # --------------------------------------------------------

        join_date = pd.to_datetime(
            result[5],
            errors="coerce",
        )

        birth_date = pd.to_datetime(
            result[3],
            errors="coerce",
        )

        retirement_date = pd.to_datetime(
            result[6],
            errors="coerce",
        )

        # --------------------------------------------------------
        # 退職者
        # --------------------------------------------------------

        if not pd.isna(retirement_date):

            result[13] = "退職済"

            result[5] = None
            result[14] = None   # 年齢
            result[16] = None   # 目標P
            result[17] = None   # 達成率

        else:

            # ----------------------------------------------------
            # N：勤続
            # ----------------------------------------------------

            result[13] = calc_year_month(
                join_date,
                end_date,
                "年",
            )

            # ----------------------------------------------------
            # O：年齢
            # ----------------------------------------------------

            result[14] = calc_year_month(
                birth_date,
                end_date,
                "歳",
            )

            # ----------------------------------------------------
            # V：勤続１年未満フラグ
            #
            # end_dateの１年前より入社日が後なら1
            # ----------------------------------------------------

            if not pd.isna(join_date) and join_date > one_year_ago:
                result[21] = 1  # V：勤続１年未満
            else:
                result[21] = 0  # V：勤続１年以上

            # ----------------------------------------------------
            # R：達成率
            # ----------------------------------------------------

            p_val = pd.to_numeric(
                result[15],
                errors="coerce",
            )

            q_val = pd.to_numeric(
                result[16],
                errors="coerce",
            )

            if pd.isna(q_val) or q_val == 0:
                result[17] = None

            elif pd.isna(p_val):
                result[17] = None

            else:
                result[17] = p_val / q_val

        # --------------------------------------------------------
        # U：実績
        # --------------------------------------------------------

        r_val = pd.to_numeric(
            result[17],
            errors="coerce",
        )

        v_val = result[21]

        if pd.isna(r_val):
            result[20] = None
        elif r_val == 0:
            result[20] = 0
        elif r_val >= 1:
            if v_val == 1:
                result[20] = 3
            else:
                result[20] = 2
        else:
            result[20] = 1

        # 勤続１年未満は実績不要
        if v_val == 1:
            result[20] = None

        # --------------------------------------------------------
        # W：対象人数 その他微調整
        # --------------------------------------------------------

        result[22] = 1  # W：対象人数
        result[23] = 1  # X：社保加入

        # 勤続1年未満
        if result[21] == 1:
            result[22] = 0  # W：対象人数
            result[16] = 0  # 目標P

        # 退職者
        if not pd.isna(retirement_date):
            result[22] = 0  # W：対象人数

        # 社保未加入
        if str(result[7]).strip() != "加入":
            result[22] = 0  # W：対象人数
            result[23] = 0  # X：社保加入

        # 配属左2桁 < 10 ＆ 取締役
        dept = str(result[12]).strip()

        if (
            len(dept) >= 2
            and dept[:2].isdigit()
            and int(dept[:2]) <= 10
            and str(result[11]).strip() == "取締役"
        ):
            result[22] = 0

        return result

    # ============================================================
    # 社員単位にまとめる
    # ============================================================

    for _, row in df.iterrows():

        dept = str(row[12]).strip()
        emp = str(row[0]).strip()

        # 配属名チェック
        if not (
            len(dept) >= 2
            and dept[:2].isdigit()
        ):
            error_rows.append(row.tolist())
            continue

        if current_emp is None:

            current_emp = emp
            current_rows = [row.tolist()]

        elif emp != current_emp:

            processed = process_employee(current_rows)

            if processed is not None:
                processed_rows.append(processed)

            current_emp = emp
            current_rows = [row.tolist()]

        else:

            current_rows.append(row.tolist())

    # 最後の社員
    if current_rows:

        processed = process_employee(current_rows)

        if processed is not None:
            processed_rows.append(processed)

    # ============================================================
    # 達成率順にソート＆順位付与
    # ============================================================
    processed_df = pd.DataFrame(
        processed_rows,
        columns=range(37),
    )

    if not processed_df.empty:
        ach_series = pd.to_numeric(processed_df[17], errors="coerce")
        join_series = pd.to_datetime(processed_df[5], errors="coerce")

        # 達成率の降順、同率なら入社日が新しい順（降順）、最後に社員番号昇順で安定ソート
        sort_helper = pd.DataFrame({
            "_ach": ach_series,
            "_join": join_series,
            "_emp": processed_df[0].astype(str),
        })
        sorted_idx = sort_helper.sort_values(
            by=["_ach", "_join", "_emp"],
            ascending=[False, False, True],
            na_position="last",
            kind="stable",
        ).index

        processed_df = processed_df.loc[sorted_idx].reset_index(drop=True)

        # 達成率がある人のみ順位を計算（同率は同順位・次順位はスキップ）
        valid_ach = pd.to_numeric(processed_df[17], errors="coerce")
        ranks = valid_ach.rank(method="min", ascending=False)

        # 達成率が空欄の人全員に「最終順位」を付ける
        last_rank = int(ranks.max()) + 1
        rank_values = [
            int(r) if not pd.isna(r) else last_rank
            for r in ranks
        ]
    else:
        rank_values = []

    # ============================================================
    # 全社出力
    # ============================================================
    rows = []

    # ヘッダ
    rows.extend(make_header(""))

    # 項目行
    rows.append(item_row.copy())

    # 出力列の順番（A列の順位は先頭で付与）
    output_columns = [
        0, 1, 9, 15, 16, 17, 13
    ]

    # 明細（A列に順位を追加）
    detail_rows = [
        [rank_values[idx]] + [row[i] for i in output_columns]
        for idx, row in enumerate(processed_df.values.tolist())
    ]

    rows.extend(detail_rows)

    # --------------------------------------------------------
    # 全社集計
    # --------------------------------------------------------

    sum_p = pd.to_numeric(
        processed_df[15],
        errors="coerce",
    ).fillna(0).sum()

    sum_q = pd.to_numeric(
        processed_df[16],
        errors="coerce",
    ).fillna(0).sum()

    # --------------------------------------------------------
    # 総合計行
    # --------------------------------------------------------

    total_row = [None] * 37

    # P：取得ポイント合計
    total_row[6] = sum_p

    # Q：目標P合計
    total_row[7] = sum_q

    # R：達成率
    if sum_q != 0:
        total_row[8] = sum_p / sum_q
    else:
        total_row[8] = None

    # W：対象人数
    total_row[13] = pd.to_numeric(
        processed_df[22],
        errors="coerce",
    ).fillna(0).sum()

    rows.append(total_row)

    # --------------------------------------------------------
    # Excel出力
    # --------------------------------------------------------

    filename = os.path.join(
        output_dir,
        "00_日勤者_正社員（個人の部）.xlsx",
    )

    pd.DataFrame(rows).to_excel(
        filename,
        index=False,
        header=False,
    )

    # ============================================================
    # エラー行
    # ============================================================

    if error_rows:

        filename = os.path.join(
            output_dir,
            "error_department_summary.xlsx",
        )

        pd.DataFrame(error_rows).to_excel(
            filename,
            index=False,
            header=False,
        )