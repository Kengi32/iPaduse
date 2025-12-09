"""財務分析ロジックモジュール

財務比率の計算と分析を行います。
"""
from typing import Dict, Optional
import pandas as pd


class FinancialAnalyzer:
    """財務分析クラス"""

    def __init__(self, financial_data: Dict[str, float]):
        """
        Args:
            financial_data: 財務データの辞書
        """
        self.data = financial_data
        self.ratios = {}

    def analyze(self) -> Dict[str, any]:
        """
        財務分析を実行

        Returns:
            分析結果の辞書
        """
        self.ratios = {
            '収益性': self._analyze_profitability(),
            '安全性': self._analyze_safety(),
            '効率性': self._analyze_efficiency(),
        }

        return self.ratios

    def _analyze_profitability(self) -> Dict[str, Optional[float]]:
        """
        収益性分析

        Returns:
            収益性指標の辞書
        """
        profitability = {}

        # ROE（自己資本利益率） = 当期純利益 / 純資産 × 100
        if '当期純利益' in self.data and '純資産' in self.data and self.data['純資産'] != 0:
            profitability['ROE'] = (self.data['当期純利益'] / self.data['純資産']) * 100
        else:
            profitability['ROE'] = None

        # ROA（総資産利益率） = 当期純利益 / 総資産 × 100
        if '当期純利益' in self.data and '総資産' in self.data and self.data['総資産'] != 0:
            profitability['ROA'] = (self.data['当期純利益'] / self.data['総資産']) * 100
        else:
            profitability['ROA'] = None

        # 売上高営業利益率 = 営業利益 / 売上高 × 100
        if '営業利益' in self.data and '売上高' in self.data and self.data['売上高'] != 0:
            profitability['売上高営業利益率'] = (self.data['営業利益'] / self.data['売上高']) * 100
        else:
            profitability['売上高営業利益率'] = None

        # 売上高経常利益率 = 経常利益 / 売上高 × 100
        if '経常利益' in self.data and '売上高' in self.data and self.data['売上高'] != 0:
            profitability['売上高経常利益率'] = (self.data['経常利益'] / self.data['売上高']) * 100
        else:
            profitability['売上高経常利益率'] = None

        # 売上高純利益率 = 当期純利益 / 売上高 × 100
        if '当期純利益' in self.data and '売上高' in self.data and self.data['売上高'] != 0:
            profitability['売上高純利益率'] = (self.data['当期純利益'] / self.data['売上高']) * 100
        else:
            profitability['売上高純利益率'] = None

        return profitability

    def _analyze_safety(self) -> Dict[str, Optional[float]]:
        """
        安全性分析

        Returns:
            安全性指標の辞書
        """
        safety = {}

        # 流動比率 = 流動資産 / 流動負債 × 100
        if '流動資産' in self.data and '流動負債' in self.data and self.data['流動負債'] != 0:
            safety['流動比率'] = (self.data['流動資産'] / self.data['流動負債']) * 100
        else:
            safety['流動比率'] = None

        # 当座比率 = 当座資産 / 流動負債 × 100
        # 当座資産がない場合は、流動資産の80%と仮定
        if '流動負債' in self.data and self.data['流動負債'] != 0:
            if '当座資産' in self.data:
                safety['当座比率'] = (self.data['当座資産'] / self.data['流動負債']) * 100
            elif '流動資産' in self.data:
                quick_assets = self.data['流動資産'] * 0.8
                safety['当座比率'] = (quick_assets / self.data['流動負債']) * 100
            else:
                safety['当座比率'] = None
        else:
            safety['当座比率'] = None

        # 自己資本比率 = 純資産 / 総資産 × 100
        if '純資産' in self.data and '総資産' in self.data and self.data['総資産'] != 0:
            safety['自己資本比率'] = (self.data['純資産'] / self.data['総資産']) * 100
        else:
            safety['自己資本比率'] = None

        # 負債比率 = 総負債 / 純資産 × 100
        if '総負債' in self.data and '純資産' in self.data and self.data['純資産'] != 0:
            safety['負債比率'] = (self.data['総負債'] / self.data['純資産']) * 100
        else:
            safety['負債比率'] = None

        return safety

    def _analyze_efficiency(self) -> Dict[str, Optional[float]]:
        """
        効率性分析

        Returns:
            効率性指標の辞書
        """
        efficiency = {}

        # 総資産回転率 = 売上高 / 総資産
        if '売上高' in self.data and '総資産' in self.data and self.data['総資産'] != 0:
            efficiency['総資産回転率'] = self.data['売上高'] / self.data['総資産']
        else:
            efficiency['総資産回転率'] = None

        return efficiency

    def get_summary(self) -> pd.DataFrame:
        """
        分析結果のサマリーをDataFrameで取得

        Returns:
            分析結果のDataFrame
        """
        summary_data = []

        for category, metrics in self.ratios.items():
            for metric_name, value in metrics.items():
                summary_data.append({
                    'カテゴリ': category,
                    '指標': metric_name,
                    '値': value,
                    '単位': self._get_unit(metric_name)
                })

        return pd.DataFrame(summary_data)

    def _get_unit(self, metric_name: str) -> str:
        """
        指標の単位を取得

        Args:
            metric_name: 指標名

        Returns:
            単位の文字列
        """
        if '回転率' in metric_name:
            return '回'
        else:
            return '%'

    def get_evaluation(self, metric_name: str, value: Optional[float]) -> str:
        """
        指標の評価を取得

        Args:
            metric_name: 指標名
            value: 指標の値

        Returns:
            評価の文字列
        """
        if value is None:
            return 'データ不足'

        # 各指標の評価基準
        evaluations = {
            'ROE': [(15, '優良'), (10, '良好'), (5, '普通'), (0, '要改善')],
            'ROA': [(10, '優良'), (5, '良好'), (2, '普通'), (0, '要改善')],
            '売上高営業利益率': [(10, '優良'), (5, '良好'), (2, '普通'), (0, '要改善')],
            '売上高経常利益率': [(10, '優良'), (5, '良好'), (2, '普通'), (0, '要改善')],
            '売上高純利益率': [(8, '優良'), (4, '良好'), (1, '普通'), (0, '要改善')],
            '流動比率': [(200, '優良'), (150, '良好'), (100, '普通'), (0, '要改善')],
            '当座比率': [(150, '優良'), (100, '良好'), (80, '普通'), (0, '要改善')],
            '自己資本比率': [(50, '優良'), (40, '良好'), (30, '普通'), (0, '要改善')],
            '負債比率': [(0, '優良'), (50, '良好'), (100, '普通'), (200, '要改善')],  # 低いほど良い
            '総資産回転率': [(1.5, '優良'), (1.0, '良好'), (0.5, '普通'), (0, '要改善')],
        }

        if metric_name not in evaluations:
            return '評価基準なし'

        criteria = evaluations[metric_name]

        # 負債比率は低いほど良いため、逆順で評価
        if metric_name == '負債比率':
            for threshold, evaluation in criteria:
                if value <= threshold:
                    return evaluation
            return '要改善'
        else:
            for threshold, evaluation in criteria:
                if value >= threshold:
                    return evaluation
            return '要改善'
