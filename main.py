#
# 満期管理から契約・社員・配属を抽出し、損保キャンペーン集計表を作成する
#
import configparser
from input_file_data import input_file_data           # 満期管理の全明細 
from output_by_meisai import output_by_meisai         # 支社・営業所別明細
from output_by_summary import output_by_summary       # 支社・営業所別集計
from output_by_summary_bonus_sei import output_by_summary_bonus_sei     # 正社員別集計
from output_by_summary_bonus_syoku import output_by_summary_bonus_syoku # 嘱託社員別集計
from output_by_summary_award_yakushoku import output_by_summary_award_yakushoku # 職種別集計
from output_by_summary_award_eigyo import output_by_summary_award_eigyo # 職種別集計
from output_by_summary_award_kidou import output_by_summary_award_kidou # 職種別集計
from output_by_summary_award_jyouchu import output_by_summary_award_jyouchu # 職種別集計
from output_by_summary_award_jimu_sei import output_by_summary_award_jimu_sei # 職種別集計
from output_by_summary_award_jimu_syoku import output_by_summary_award_jimu_syoku # 職種別集計
from output_by_summary_award_day_sei import output_by_summary_award_day_sei # 職種別集計
from output_by_summary_award_day_syoku import output_by_summary_award_day_syoku # 職種別集計
from process_excel_meisai_files import process_excel_meisai_files   # EXCEL 整形 
from process_excel_meisai_files import process_excel_meisai_files   # EXCEL 整形 
from process_excel_summary_files import process_excel_summary_files   # EXCEL 整形 
from process_excel_summary_files_bonus import process_excel_summary_files_bonus # EXCEL 整形 
from process_excel_summary_files_award import process_excel_summary_files_award # EXCEL 整形 

def main():
    config = configparser.ConfigParser()
    config.read('config.ini', encoding='utf-8')
    # 入出力として登録
    input_file = config['files']['input_file']
    contract_tab = config['files']['contract_tab']
    member_tab = config['files']['member_tab']
    contract_file = config['files']['contract_file']
    member_file = config['files']['member_file']
    meisai_file = config['files']['meisai_file']
    error_file = config['files']['error_file']
    output_file = config['files']['output_file']
    output_dir = config['files']['output_dir']

    end_date = config['settings']['end_date']
    send_result = config['settings']['send_result']

    # 社員名簿に対し満期管理から契約を取得し left join
    # 始期日迄の１年分出力 12/01 ~ 11/30
    input_file_data(input_file, contract_tab, member_tab, contract_file, member_file, meisai_file, error_file, end_date)

    # 支社・営業所別明細出力
    output_by_meisai(meisai_file, output_dir)

    # 支社・営業所別集計出力
    output_by_summary(meisai_file, output_dir, end_date)

    # 正社員・嘱託社員・職種別集計出力
    output_by_summary_bonus_sei(meisai_file, output_dir, end_date)
    output_by_summary_bonus_syoku(meisai_file, output_dir, end_date)
    output_by_summary_award_eigyo(meisai_file, output_dir, end_date)
    output_by_summary_award_yakushoku(meisai_file, output_dir, end_date)
    output_by_summary_award_kidou(meisai_file, output_dir, end_date)
    output_by_summary_award_jyouchu(meisai_file, output_dir, end_date)
    output_by_summary_award_jimu_sei(meisai_file, output_dir, end_date)
    output_by_summary_award_jimu_syoku(meisai_file, output_dir, end_date)
    output_by_summary_award_day_sei(meisai_file, output_dir, end_date)
    output_by_summary_award_day_syoku(meisai_file, output_dir, end_date)

    # 明細表作成
    process_excel_meisai_files(output_dir)

    # 集計表作成
    process_excel_summary_files(output_dir)         #（所属）
    process_excel_summary_files_bonus(output_dir)   #（精査中）
    process_excel_summary_files_award(output_dir)   #（個人の部）


    # 集計表・明細表マージ
    #merge_excels_to_new_file(output_dir, output_file)

    # 「ベクトル賞」「未達成部署・営業所」ブロック分け
    #decorate_header_tabs(output_file, campaign_year)


if __name__ == "__main__":
    main()
