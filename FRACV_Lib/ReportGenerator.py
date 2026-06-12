import os
import csv
import datetime
import pandas as pd

class ReportGenerator:
    def __init__(self, output_dir):
        self.output_dir = output_dir
        self.master_csv_path = os.path.join(output_dir, "FRACV_Master_Raw.csv")
        self.master_excel_path = os.path.join(output_dir, "FRACV_Final_Research_Table.xlsx")
        self.evidence_folder = "Evidence_Screenshots"
        
        # 确保输出目录和截图目录存在
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
        
        full_evidence_path = os.path.join(self.output_dir, self.evidence_folder)
        if not os.path.exists(full_evidence_path):
            os.makedirs(full_evidence_path)

    def log_case_data(self, case_results):
        """
        将单例数据追加到 CSV 缓存中
        case_results 格式: {'Case_ID': '001', 'Df_AP': 1.45, 'R2': 0.98, 'MVI_Prob': 0.85...}
        """
        file_exists = os.path.isfile(self.master_csv_path)
        
        with open(self.master_csv_path, 'a', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=case_results.keys())
            if not file_exists:
                writer.writeheader()
            writer.writerow(case_results)

    def generate_linked_master_table(self):
        """
        将 CSV 转化为带超链接的 Excel 审计大表
        """
        if not os.path.exists(self.master_csv_path):
            print("Error: No raw CSV data found.")
            return

        # 1. 读取原始数据
        df = pd.read_csv(self.master_csv_path)

        # 2. 构造本地证据链接 (使用相对路径增强文件夹可移植性)
        # 假设截图命名规则已在逻辑类中统一定义
        df['Evidence_Link'] = df['Case_ID'].apply(
            lambda x: os.path.join(self.evidence_folder, f"{x}_Evidence.png")
        )

        # 3. 使用 XlsxWriter 引擎创建 Excel 并美化
        writer = pd.ExcelWriter(self.master_excel_path, engine='xlsxwriter')
        df.to_excel(writer, sheet_name='FRAC-V_Results', index=False)

        workbook  = writer.book
        worksheet = writer.sheets['FRAC-V_Results']

        # 4. 定义样式：表头、超链接、警告色
        header_format = workbook.add_format({'bold': True, 'bg_color': '#D7E4BC', 'border': 1})
        link_format = workbook.add_format({'color': 'blue', 'underline': 1})
        warning_format = workbook.add_format({'bg_color': '#FFC7CE', 'font_color': '#9C0006'}) # R2偏低警告
        
        # 5. 遍历表格，将路径转为可点击的超链接
        link_col_idx = df.columns.get_loc('Evidence_Link')
        for row_num in range(1, len(df) + 1):
            rel_path = df.iloc[row_num-1]['Evidence_Link']
            # 使用 external: 前缀在 Excel 中创建指向本地文件的链接
            worksheet.write_url(row_num, link_col_idx, f"external:{rel_path}", 
                                string="View Evidence", cell_format=link_format)

        # 6. 冻结首行，方便大数据量滚动
        worksheet.freeze_panes(1, 0)
        writer.close()
        
        print(f"--- 带有超链接的审计大表已生成: {self.master_excel_path} ---")

    def create_case_summary_text(self, case_id, df_val, r2_val):
        """生成一段可复制到病历或报告中的文本描述"""
        status = "High Complexity" if df_val > 1.4 else "Low Complexity"
        summary = f"Case {case_id}: Fractal Dimension (Df) = {df_val:.3f} (R^2={r2_val:.3f}). Status: {status}."
        return summary