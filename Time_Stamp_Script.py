import os
from datetime import datetime
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import PatternFill

source_path = "C:/Users/aman.sharma2/Downloads/Plymouth/Compare_data/Excel_File/414_failure_report_hyperion.xlsx"
target_path = "C:/Users/aman.sharma2/Downloads/Plymouth/Compare_data/Excel_File/414_failure_report_powerbi.xlsx"

source = pd.read_excel(source_path)
target = pd.read_excel(target_path)

source.set_index('Policy Number', inplace=True)
target.set_index('Policy Number', inplace=True)


preserve_leading_zeros = ['AGENCY CODE', 'PRODUCER NUMBER']

def normalize(df, preserve_cols):
    def normalize_value(x, col_name):
        if pd.isna(x) or str(x).strip() == '':
            return '-'
        elif isinstance(x, float):
            return round(x, 5)
        elif isinstance(x, pd.Timestamp):
            if col_name == 'Process Date':
                return x.strftime('%m/%d/%y')
            else:
                x_str = x.strftime('%Y-%m-%d %H:%M:%S')
                if x_str.endswith('00:00:00'):
                    return x_str.split(' ')[0]
                else:
                    return x_str
        else:
            return str(x).strip() if col_name not in preserve_cols else str(x)

    df = df.apply(lambda col: col.apply(lambda x: normalize_value(x, col.name)))
    return df

source = normalize(source, preserve_leading_zeros)
target = normalize(target, preserve_leading_zeros)

for date_col in ['Process Date', 'Effective Date']:
    if date_col in source.columns:
        source[date_col] = pd.to_datetime(source[date_col], errors='coerce').dt.strftime('%m/%d/%y')
    if date_col in target.columns:
        target[date_col] = pd.to_datetime(target[date_col], errors='coerce').dt.strftime('%m/%d/%y')

source = source.astype(str)
target = target.astype(str)

matched_data = pd.DataFrame(columns=source.columns)
mismatched_data = pd.DataFrame()

match_count = 0
mismatch_count = 0

for policy_number in source.index:
    if policy_number in target.index:
        source_row = source.loc[policy_number]
        target_row = target.loc[policy_number]

        if source_row.equals(target_row):
            matched_data = pd.concat([matched_data, source_row.to_frame().T])
            match_count += 1
        else:
            source_row.name = f"{policy_number}_source"
            target_row.name = f"{policy_number}_target"
            combined_diff = pd.concat([source_row, target_row], axis=1).T
            mismatched_data = pd.concat([mismatched_data, combined_diff])
            mismatch_count += 1
    else:
        source_row = source.loc[policy_number]
        source_row.name = f"{policy_number}_source"
        mismatched_data = pd.concat([mismatched_data, source_row.to_frame().T])
        mismatch_count += 1

print(f"Match Count: {match_count}")
print(f"Mismatch Count: {mismatch_count}")

target_file_name = os.path.splitext(os.path.basename(target_path))[0]
timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
output_file_name = f"{target_file_name}_report_{timestamp}.xlsx"
output_directory = r"C:\Users\aman.sharma2\Downloads\Plymouth\Compare_data\Reports"
output_path = os.path.join(output_directory, output_file_name)

with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
    matched_data.to_excel(writer, sheet_name='Matched Data')
    mismatched_data.to_excel(writer, sheet_name='Mismatched Data')

wb = load_workbook(output_path)
ws_mismatch = wb['Mismatched Data']

highlight_fill = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")

for col in ws_mismatch.iter_cols(min_col=2, min_row=2):
    for index in range(0, len(col)-1, 2):
        if col[index].value != col[index+1].value:
            col[index].fill = highlight_fill
            col[index+1].fill = highlight_fill

wb.save(output_path)

print("Comparison complete. Results saved to:", output_path)
