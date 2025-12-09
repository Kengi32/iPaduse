"""サンプル財務データExcelファイルの作成"""
import pandas as pd
import openpyxl

# サンプルデータ
data = {
    '項目': [
        # 貸借対照表
        '総資産',
        '流動資産',
        '固定資産',
        '総負債',
        '流動負債',
        '純資産',
        # 損益計算書
        '売上高',
        '営業利益',
        '経常利益',
        '当期純利益',
    ],
    '金額': [
        # 貸借対照表
        10000000000,  # 100億円
        6000000000,   # 60億円
        4000000000,   # 40億円
        4000000000,   # 40億円
        2000000000,   # 20億円
        6000000000,   # 60億円
        # 損益計算書
        15000000000,  # 150億円
        1500000000,   # 15億円
        1400000000,   # 14億円
        900000000,    # 9億円
    ]
}

# DataFrameの作成
df = pd.DataFrame(data)

# Excelファイルとして保存
output_file = 'data/sample/sample_financial_data.xlsx'
df.to_excel(output_file, index=False, header=False)

print(f"サンプルファイルを作成しました: {output_file}")
print("\n内容:")
print(df.to_string(index=False))
