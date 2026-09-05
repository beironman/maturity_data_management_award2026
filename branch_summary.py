#
# 拠点別集計表作成
#
import pandas as pd
from openpyxl import load_workbook
from datetime import datetime
from dateutil.relativedelta import relativedelta
from openpyxl.styles import PatternFill, Font, Alignment
from utils.date_utils import calculate_start_date
from utils.styles_utils import load_member_info
from utils.styles_utils import load_group_info
from utils.styles_utils import position_to_target
from collections import defaultdict
from got_point_util import collect_got_points

# 社員番号順にソートされているエクセルファイル output_file, output_tab を読み込み
#   end_date から集計期間を算出（end_date の１年前から end_date 迄）
#   取得ポイントを集計
#   社員番号が変わったら、output_file の member_tab から、入社年月日、退社年月日、役職、配属、目標ポイント、社会保険を取得
#   役職が "取締役"の場合、処理なし
#   目標ポイントの対応表 position_to_target()
#
#   配属をキーに、group_list から所属を取得
#   所属別集計 TBL [順位、所属、取得ポイント、目標ポイント、達成率、対象人数、達成人数、調整率、調整ポイント、評価、前年度]
#   入社１年未満・退職者・社保未加入者
#       取得ポイントのみ加算、目標ポイント・対象人数は加算しない
#   入社１年未満・退職者・社保未加入者以外
#       取得ポイント、目標ポイントを加算、対象人数に１を追加
#       取得ポイント／目標ポイント > 100% => 達成人数に１を追加#

# 入社１年未満・退職者・社保未加入者
def is_valid_for_target(emp_id, emp_info, start_date, end_date):
    # name = emp_info.get("name", "（名前なし）")
    # department = emp_info.get("department", "（部署不明）")
    # print(f"✅ 対象者: {emp_id} / {name} / {department}")
    join_date = emp_info["join_date"]
    leave_date = emp_info["leave_date"]
    social_insurance = emp_info["social_insurance"]

    # 入社1年未満
    if join_date and join_date > start_date:
            return False

    # 退職済み（start_date より前に退職）
    if leave_date and leave_date < end_date:
        return False

    # 社保未加入（False または 0 など）
    #if not social_insurance:
    if emp_info.get("social_insurance") != "加入":
        return False

    return True

# 部署・営業所集計処理
def branch_summary_data(input_file, output_file, member_tab, group_list, end_date):
    if isinstance(end_date, str):
        end_date = datetime.strptime(end_date, "%Y/%m/%d")
    start_date = calculate_start_date(end_date)

    # 社員データは input_file を使う
    wb_in = load_workbook(input_file, data_only=True)
    ws_member = wb_in[member_tab]
    # 社員情報を辞書化
    member_info = load_member_info(ws_member)

    # 実績データと出力は output_file を使う
    #wb_out = load_workbook(output_file)
    wb_out = load_workbook(output_file, data_only=True)
    ws_output = wb_out["ALL"]
    
    # 取得ポイントを集計
    got_point_dict = collect_got_points(ws_output)

    # group_dict を読み込む！
    group_dict = load_group_info(group_list, sheet_name="Group")

    # 所属別集計用の辞書（初期値0で自動生成）
    summary = defaultdict(lambda: {
        "取得ポイント": 0,
        "目標ポイント": 0,
        "対象人数": 0,
        "達成人数": 0,
        "調整率": 0,
        "調整ポイント": 0,
        "評価": "",
        "前年度": ""
    })

    for emp_id, emp_info in member_info.items():
        position = emp_info["position"]
        if position == "取締役":
            continue  # 処理なし

        got_point = got_point_dict.get(emp_id, 0)
        target_point = emp_info.get("target_point", 0)
        department = emp_info.get("department")
        group = group_dict.get(department, "未設定")
        if isinstance(group, dict):
            group = list(group.values())[0]
        # デバッグ用に出力してみよう！
        # if department not in group_dict:
        #     print(f"⚠️ 未設定部門: '{department}' が group_dict に見つかりません")

        # 所属が未設定でも集計対象にする（後で確認しやすい）
        group_data = summary[group]
        # 前年度順位をセット（初回のみ）
        group_info = group_dict.get(department, {})
        if group_data["前年度"] == 0:
            group_data["前年度"] = group_info.get("前年度", 0)

        # 取得ポイントは常に加算
        group_data["取得ポイント"] += got_point

        # 対象者かどうか判定
        if is_valid_for_target(emp_id, emp_info, start_date, end_date):
            group_data["目標ポイント"] += target_point
            group_data["対象人数"] += 1
            if target_point and got_point / target_point >= 1:
                group_data["達成人数"] += 1
        # 対象外：取得ポイントのみ加算済み、他はスキップ

    for group, data in summary.items():
        print(f"{group}: 取得ポイント = {data['取得ポイント']}")
        if data["目標ポイント"]:
            data["達成率"] = round(data["取得ポイント"] / data["目標ポイント"] * 100, 1)
        else:
            data["達成率"] = 0.0

        # 調整ポイント（全員達成してたら10%）
        if data["対象人数"] > 0 and data["対象人数"] == data["達成人数"]:
            data["調整率"] = 10
            data["調整ポイント"] = round(data["対象人数"] * 10)
        else:
            data["調整率"] = 0
            data["調整ポイント"] = 0
        data["評価"] = data["達成率"] + data["調整ポイント"]

    # 出力シート作成
    sheet_name = "ベクトル"
    if sheet_name in wb_out.sheetnames:
        del wb_out[sheet_name]
    ws_summary = wb_out.create_sheet(title=sheet_name)

    # ヘッダー
    ws_summary.append(["順位", "所属", "取得ポイント", "目標ポイント", "達成率", "対象人数", "達成人数", "調整P", "評価", "前年度"])

    # 出力ループ
    rows = list(summary.items())
    # 調整ポイント順（降順）でソート！
    rows.sort(key=lambda x: x[1]["調整ポイント"], reverse=True)
    for i, (g, d) in enumerate(rows, start=1):
        ws_summary.append([
            i, g,
            d["取得ポイント"],
            d["目標ポイント"],
            d["達成率"] / 100,         # E列
            d["対象人数"],
            d["達成人数"],
            #d["調整率"] / 100,         # H列
            d["調整ポイント"] / 100,   # I列
            d["評価"] / 100,           # J列
            d["前年度"]
        ])

    # データ出力
    # for group, data in summary.items():
    #     rate = (data["取得ポイント"] / data["目標ポイント"] * 100) if data["目標ポイント"] else 0
    #     ws_summary.append([
    #         group,
    #         data["取得ポイント"],
    #         data["目標ポイント"],
    #         f"{rate:.1f}%",
    #         data["対象人数"],
    #         data["達成人数"]
    #     ])

    # パーセント表示を適用（E, H, I, J列）
    percent_cols = [5, 8, 9, 10]  # Excel列番号（1始まり）→ E, H, I, J
    for col in percent_cols:
        for row in ws_summary.iter_rows(min_row=2, min_col=col, max_col=col):
            for cell in row:
                cell.number_format = '0%'

    wb_out.save(output_file)
    print(f"出力完了：{output_file}")
    print("=== 拠点別集計処理が完了しました ===")

