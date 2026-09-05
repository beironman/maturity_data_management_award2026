#
# 満期管理から契約・社員・配属を抽出し、損保キャンペーン集計表を作成する
#
import configparser
from input_file_data import input_file_data           # 満期管理の全明細 
from output_by_meisai import output_by_meisai         # 支社・営業所別明細
from output_by_summary import output_by_summary       # 支社・営業所別集計

#from branch_summary import branch_summary_data      # 拠点別集計表作成
#from decorate_header import decorate_header_tabs    # ヘッダ作成
#from decorate_footer import decorate_footer_tabs    # フッタ作成
#from got_point_util import collect_got_points, write_got_point_sheet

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
    output_file = config['files']['output_file']
    output_dir = config['files']['output_dir']

    end_date = config['settings']['end_date']
    send_result = config['settings']['send_result']

    # 社員名簿に対し満期管理から契約を取得し left join
    # 始期日迄の１年分出力 12/01 ~ 11/30
    #input_file_data(input_file, contract_tab, member_tab, contract_file, member_file, end_date)
    input_file_data(input_file, contract_tab, member_tab, contract_file, member_file, meisai_file)

    # 支社・営業所別明細出力
    output_by_meisai(meisai_file, output_dir)

    # 支社・営業所別集計出力
    output_by_summary(meisai_file, output_dir)

    # タブ作成
    #output_tab_data(output_file)

    # 取得ポイント集計
    #got_point_dict = collect_got_points(output_file)

    # 集計結果を別タブに出力
    #write_got_point_sheet(wb, got_point_dict, sheet_name="取得ポイント集計")

    # 集計表作成
    #branch_summary_data(input_file, output_file, member_tab, group_list, end_date=end_date)

    # Summary を読んで、達成率順にソートし、順位を付けて出力

    # ヘッダ作成
    # 「ベクトル賞」「未達成部署・営業所」ブロック分け
    #decorate_header_tabs(output_file, campaign_year)

    # フッタ作成
    #decorate_footer_tabs(output_file)

if __name__ == "__main__":
    main()
