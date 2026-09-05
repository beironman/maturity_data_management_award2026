#
# 背景色・目標ポイント定義
#
# from utils.styles_utils import fill_pink, fill_green, fill_red, fill_yellow, fill_orange, fills, position_to_target

# # 例：役職に応じて行に色をつける
# for row in ws.iter_rows(min_row=4):  # データ行だけ対象にする場合
#     role = row[3].value  # たとえばD列に役職があると仮定
#     if role in fills:
#         for cell in row:
#             cell.fill = fills[role]

# styles.py
from openpyxl.styles import PatternFill

#center_align = Alignment(horizontal='center', vertical='center')
header_font = Font(bold=True, size=11, name="游ゴシック")  # お好みでフォント名やサイズを調整してね
header_fill = PatternFill(start_color="BDD7EE", end_color="BDD7EE", fill_type="solid")

# ヘッダ用色定義
fill_pink = PatternFill(start_color="FFCCFF", end_color="FFCCFF", fill_type="solid")    # 保険未加入
fill_green = PatternFill(start_color="C6E0B4", end_color="C6E0B4", fill_type="solid")   # 入社１年未満
fill_red = PatternFill(start_color="FF0000", end_color="FF0000", fill_type="solid")     # 実績0
fill_yellow = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")  # 目標未達成
fill_orange = PatternFill(start_color="FFCC99", end_color="FFCC99", fill_type="solid")  # 入社１年未満で達成

# 行背景色の対応表
fills = {
    "主任": PatternFill(start_color="FFE699", end_color="FFE699", fill_type="solid"),     # ゴールド
    "課長代理": PatternFill(start_color="A9D08E", end_color="A9D08E", fill_type="solid"),  # 緑
    "課長": PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid"),     # 薄緑
    "次長": PatternFill(start_color="E4DFEC", end_color="E4DFEC", fill_type="solid"),     # 薄紫
    "園長": PatternFill(start_color="E4DFEC", end_color="E4DFEC", fill_type="solid"),     # 薄紫
    "所長": PatternFill(start_color="F8CBAD", end_color="F8CBAD", fill_type="solid"),     # オレンジ
}

# 目標ポイントの対応表
position_to_target = {
    "嘱託社員": 4,
    "正社員": 6,
    "主任": 8,
    "課長代理": 8,
    "課長": 8,
    "次長": 8,
    "園長": 8,
    "所長": 10,
    "営業": 10,
    "役員・４": 4,
    "役員・６": 6,
    "役員・８": 8
}

# 社員情報を辞書にしておくと高速アクセスできるよ
def load_member_info(ws_member):
    member_info = {}
    for row in ws_member.iter_rows(min_row=2, values_only=True):
        emp_id = row[0]
        member_info[emp_id] = {
            "join_date":    row[3],     # 入社年月日
            "leave_date":   row[5],     # 退社年月日
            "position":     row[9],     # 役職
            "department":   row[7],     # 所属
            "target_point": position_to_target.get(row[10], 0),# 目標ポイント
            "social_insurance": row[6], # 社会保険
        }
    return member_info

# 所属・配属を辞書にしておくと高速アクセスできるよ
def load_group_info(file_path, sheet_name):
    wb = load_workbook(file_path, data_only=True)
    ws = wb[sheet_name]

    group_dict = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        group = row[0]      # 所属
        department = row[1] # 配属
        if department:
            group_dict[department] = group

    return group_dict

