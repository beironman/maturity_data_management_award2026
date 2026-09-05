#
# 日付系のユーティリティ集
#
# 複数の値を返す場合は
# def get_name_and_age():
#     return "アクア", 300

# name, age = get_name_and_age()
# print(name)  # → アクア
# print(age)   # → 300

import pandas as pd
from openpyxl import load_workbook
from datetime import datetime, date
from openpyxl.styles import PatternFill, Font, Alignment

# Execl 文字列日付を、日付に変換
def try_parse_date(text):
    """複数のフォーマットで日付をパースし、JST付きで返す"""
    JST = pytz.timezone("Asia/Tokyo")
    for fmt in ("%Y/%m/%d", "%Y-%m-%d", "%Y/%m/%d %H:%M", "%Y-%m-%d %H:%M"):
        try:
            dt = datetime.strptime(text.strip(), fmt)
            return JST.localize(dt)
        except:
            continue
    return None

# Execl 文字列日付を、日付に変換
def execl_date(value):
    if isinstance(value, (datetime, date)):
        return value if isinstance(value, date) else value.date()

    for fmt in ("%Y.%m.%d", "%Y/%m/%d", "%Y-%m-%d", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(str(value).strip(), fmt).date()
        except ValueError:
            continue

    return None

# 対象期間算出（From - To）
def calculate_start_date(end_date):
    #if isinstance(end_date, str):
    #    end_date = datetime.strptime(end_date, "%Y/%m/%d")
    # end_date は datetime 型前提
    try:
        one_year_ago = end_date.replace(year=end_date.year - 1)
    except ValueError:
        one_year_ago = end_date.replace(year=end_date.year - 1, day=28)
    return one_year_ago + timedelta(days=1)

# 入社年月日フォーマット変換
def format_join_date(date_val):
    try:
        if isinstance(date_val, datetime):
            return date_val.strftime("%Y/%m/%d")
        else:
            dt = datetime.strptime(str(date_val), "%Y/%m/%d")
            return dt.strftime("%Y/%m/%d")
    except:
        return ""

# 和暦変換関数（例：2025/11/30 → 令和7年11月30日）
def to_japanese_era(date_val):
    try:
        if not isinstance(date_val, datetime):
            date_val = datetime.strptime(str(date_val), "%Y/%m/%d")

        year = date_val.year
        month = date_val.month
        day = date_val.day

        if year >= 2019:
            era = "令和"
            era_year = year - 2018
        elif year >= 1989:
            era = "平成"
            era_year = year - 1988
        elif year >= 1926:
            era = "昭和"
            era_year = year - 1925
        else:
            return date_val.strftime("%Y/%m/%d")  # 対応外は西暦のまま

        era_year_str = "元" if era_year == 1 else str(era_year)
        return f"{era}{era_year_str}年{month}月{day}日"
    except:
        return ""

# 現在までの勤続年月数を計算（〇年〇ヶ月）
def calculate_service(date_val, base_date, retire_date=None):
    try:
        # --- 退職日チェック（NaN・空欄を除外して判定） ---
        if retire_date and not pd.isna(retire_date) and str(retire_date).strip() != "":
            # retire_date が日付型でない時だけパース
            if not isinstance(retire_date, datetime):
                retire_date = datetime.strptime(str(retire_date), "%Y/%m/%d")
            return "退職済"

        # 入社日が空なら空欄
        if not date_val or pd.isna(date_val):
            return ""

        # 入社日を datetime に統一
        if not isinstance(date_val, datetime):
            date_val = datetime.strptime(str(date_val), "%Y/%m/%d")

        # 勤続月数計算
        total_months = (base_date.year - date_val.year) * 12 + (base_date.month - date_val.month)

        # 入社日が1日なら1ヶ月加算
        if date_val.day == 1:
            total_months += 1

        years = total_months // 12
        months = total_months % 12

        return f"{years}年{months}ヶ月"

    except Exception as e:
        print(f"勤続年数エラー: {e}")
        return ""

# 現在の年齢を計算（〇年〇ヶ月）
def calculate_age(birth_val, base_date):
    try:
        if not birth_val or str(birth_val).strip() == "":
            return ""

        if isinstance(birth_val, float) and pd.isna(birth_val):
            return ""

        if not isinstance(birth_val, datetime):
            birth_val = datetime.strptime(str(birth_val), "%Y/%m/%d")

        total_months = (base_date.year - birth_val.year) * 12 + (base_date.month - birth_val.month)

        if birth_val.day == 1:
            total_months += 1

        years = total_months // 12
        months = total_months % 12

        return f"{years}歳{months}ヶ月"
    except Exception as e:
        print(f"年齢エラー: {e}")
        return ""
