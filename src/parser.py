"""財務書類のパーサーモジュール

PDFとExcelファイルから財務データを抽出します。
"""
import pandas as pd
import pdfplumber
from typing import Dict, Optional
import io


class FinancialDocumentParser:
    """財務書類パーサー"""

    def __init__(self):
        self.supported_formats = ['.xlsx', '.xls', '.pdf']

    def parse(self, file, filename: str) -> Optional[Dict[str, float]]:
        """
        ファイルから財務データを抽出

        Args:
            file: アップロードされたファイルオブジェクト
            filename: ファイル名

        Returns:
            財務データの辞書、パース失敗時はNone
        """
        file_extension = filename.lower().split('.')[-1]

        if file_extension in ['xlsx', 'xls']:
            return self._parse_excel(file)
        elif file_extension == 'pdf':
            return self._parse_pdf(file)
        else:
            return None

    def _parse_excel(self, file) -> Optional[Dict[str, float]]:
        """
        Excelファイルから財務データを抽出

        期待されるフォーマット:
        - A列: 項目名
        - B列: 金額（数値）
        """
        try:
            df = pd.read_excel(file, header=None)

            # データを辞書に変換
            financial_data = {}
            for index, row in df.iterrows():
                if len(row) >= 2 and pd.notna(row[0]) and pd.notna(row[1]):
                    key = str(row[0]).strip()
                    try:
                        value = float(row[1])
                        financial_data[key] = value
                    except (ValueError, TypeError):
                        continue

            return self._normalize_keys(financial_data)
        except Exception as e:
            print(f"Excel解析エラー: {e}")
            return None

    def _parse_pdf(self, file) -> Optional[Dict[str, float]]:
        """
        PDFファイルから財務データを抽出

        簡易的なテキスト抽出を行います。
        """
        try:
            financial_data = {}

            with pdfplumber.open(file) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        lines = text.split('\n')
                        for line in lines:
                            # 簡易的なパターンマッチング
                            parts = line.split()
                            if len(parts) >= 2:
                                try:
                                    # 最後の要素を数値として取得
                                    value_str = parts[-1].replace(',', '').replace('¥', '')
                                    value = float(value_str)
                                    key = ' '.join(parts[:-1]).strip()
                                    if key:
                                        financial_data[key] = value
                                except (ValueError, TypeError):
                                    continue

            return self._normalize_keys(financial_data)
        except Exception as e:
            print(f"PDF解析エラー: {e}")
            return None

    def _normalize_keys(self, data: Dict[str, float]) -> Dict[str, float]:
        """
        キーを標準化して統一されたキー名に変換
        """
        normalized = {}

        # キーマッピング辞書
        key_mappings = {
            # 貸借対照表
            '総資産': ['総資産', '資産合計', '資産の部合計', 'total_assets'],
            '流動資産': ['流動資産', '流動資産合計', 'current_assets'],
            '固定資産': ['固定資産', '固定資産合計', 'fixed_assets'],
            '総負債': ['総負債', '負債合計', '負債の部合計', 'total_liabilities'],
            '流動負債': ['流動負債', '流動負債合計', 'current_liabilities'],
            '純資産': ['純資産', '純資産合計', '自己資本', '資本合計', 'net_assets', 'equity'],

            # 損益計算書
            '売上高': ['売上高', '売上', '営業収益', 'revenue', 'sales'],
            '営業利益': ['営業利益', 'operating_income'],
            '経常利益': ['経常利益', 'ordinary_income'],
            '当期純利益': ['当期純利益', '純利益', '当期利益', 'net_income'],

            # 追加項目
            '当座資産': ['当座資産', 'quick_assets'],
        }

        # データのキーを標準化
        for standard_key, possible_keys in key_mappings.items():
            for data_key, value in data.items():
                for possible_key in possible_keys:
                    if possible_key.lower() in data_key.lower():
                        normalized[standard_key] = value
                        break

        return normalized

    def create_sample_data(self) -> Dict[str, float]:
        """
        サンプルの財務データを生成（テスト用）
        """
        return {
            # 貸借対照表
            '総資産': 10000000000,  # 100億円
            '流動資産': 6000000000,  # 60億円
            '固定資産': 4000000000,  # 40億円
            '総負債': 4000000000,   # 40億円
            '流動負債': 2000000000,  # 20億円
            '純資産': 6000000000,    # 60億円

            # 損益計算書
            '売上高': 15000000000,   # 150億円
            '営業利益': 1500000000,  # 15億円
            '経常利益': 1400000000,  # 14億円
            '当期純利益': 900000000, # 9億円
        }
