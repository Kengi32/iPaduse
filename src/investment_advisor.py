"""投資判断アドバイザーモジュール

財務分析結果を基に投資判断の材料を提供します。
"""
from typing import Dict, List, Tuple
import pandas as pd


class InvestmentAdvisor:
    """投資判断アドバイザークラス"""

    def __init__(self, analysis_results: Dict[str, Dict[str, float]]):
        """
        Args:
            analysis_results: 財務分析結果の辞書
        """
        self.analysis_results = analysis_results
        self.scores = {}
        self.total_score = 0

    def evaluate(self) -> Dict[str, any]:
        """
        投資判断の評価を実施

        Returns:
            評価結果の辞書
        """
        self._calculate_scores()
        recommendation = self._generate_recommendation()
        strengths, weaknesses = self._identify_strengths_weaknesses()

        return {
            'スコア': self.scores,
            '総合スコア': self.total_score,
            '投資推奨度': recommendation,
            '強み': strengths,
            '弱み': weaknesses,
        }

    def _calculate_scores(self):
        """
        各カテゴリのスコアを計算（100点満点）
        """
        # 収益性スコア
        if '収益性' in self.analysis_results:
            profitability = self.analysis_results['収益性']
            roe = profitability.get('ROE', 0) or 0
            roa = profitability.get('ROA', 0) or 0
            operating_margin = profitability.get('売上高営業利益率', 0) or 0

            # ROE: 15%以上で満点
            roe_score = min((roe / 15) * 100, 100)
            # ROA: 10%以上で満点
            roa_score = min((roa / 10) * 100, 100)
            # 営業利益率: 10%以上で満点
            margin_score = min((operating_margin / 10) * 100, 100)

            self.scores['収益性'] = (roe_score * 0.4 + roa_score * 0.3 + margin_score * 0.3)
        else:
            self.scores['収益性'] = 0

        # 安全性スコア
        if '安全性' in self.analysis_results:
            safety = self.analysis_results['安全性']
            current_ratio = safety.get('流動比率', 0) or 0
            equity_ratio = safety.get('自己資本比率', 0) or 0
            debt_ratio = safety.get('負債比率', 0) or 0

            # 流動比率: 200%以上で満点
            current_ratio_score = min((current_ratio / 200) * 100, 100)
            # 自己資本比率: 50%以上で満点
            equity_ratio_score = min((equity_ratio / 50) * 100, 100)
            # 負債比率: 50%以下で満点（低いほど良い）
            debt_ratio_score = max(100 - (debt_ratio / 50) * 100, 0)

            self.scores['安全性'] = (current_ratio_score * 0.3 + equity_ratio_score * 0.4 + debt_ratio_score * 0.3)
        else:
            self.scores['安全性'] = 0

        # 効率性スコア
        if '効率性' in self.analysis_results:
            efficiency = self.analysis_results['効率性']
            asset_turnover = efficiency.get('総資産回転率', 0) or 0

            # 総資産回転率: 1.5回以上で満点
            turnover_score = min((asset_turnover / 1.5) * 100, 100)

            self.scores['効率性'] = turnover_score
        else:
            self.scores['効率性'] = 0

        # 総合スコア（加重平均）
        self.total_score = (
            self.scores['収益性'] * 0.4 +
            self.scores['安全性'] * 0.4 +
            self.scores['効率性'] * 0.2
        )

    def _generate_recommendation(self) -> str:
        """
        総合スコアに基づく投資推奨度を生成

        Returns:
            推奨度の文字列
        """
        if self.total_score >= 80:
            return '強く推奨（★★★★★）'
        elif self.total_score >= 65:
            return '推奨（★★★★☆）'
        elif self.total_score >= 50:
            return '中立（★★★☆☆）'
        elif self.total_score >= 35:
            return '慎重に検討（★★☆☆☆）'
        else:
            return '非推奨（★☆☆☆☆）'

    def _identify_strengths_weaknesses(self) -> Tuple[List[str], List[str]]:
        """
        強みと弱みを特定

        Returns:
            (強みのリスト, 弱みのリスト)
        """
        strengths = []
        weaknesses = []

        # 収益性の評価
        if '収益性' in self.analysis_results:
            profitability = self.analysis_results['収益性']

            if profitability.get('ROE', 0) and profitability['ROE'] >= 15:
                strengths.append(f"高いROE（{profitability['ROE']:.2f}%）- 株主資本を効率的に活用")
            elif profitability.get('ROE', 0) and profitability['ROE'] < 5:
                weaknesses.append(f"低いROE（{profitability['ROE']:.2f}%）- 収益性の改善が必要")

            if profitability.get('売上高営業利益率', 0) and profitability['売上高営業利益率'] >= 10:
                strengths.append(f"高い営業利益率（{profitability['売上高営業利益率']:.2f}%）- 本業での稼ぐ力が強い")
            elif profitability.get('売上高営業利益率', 0) and profitability['売上高営業利益率'] < 2:
                weaknesses.append(f"低い営業利益率（{profitability['売上高営業利益率']:.2f}%）- 本業での収益性が低い")

        # 安全性の評価
        if '安全性' in self.analysis_results:
            safety = self.analysis_results['安全性']

            if safety.get('自己資本比率', 0) and safety['自己資本比率'] >= 50:
                strengths.append(f"高い自己資本比率（{safety['自己資本比率']:.2f}%）- 財務基盤が安定")
            elif safety.get('自己資本比率', 0) and safety['自己資本比率'] < 30:
                weaknesses.append(f"低い自己資本比率（{safety['自己資本比率']:.2f}%）- 財務リスクが高い")

            if safety.get('流動比率', 0) and safety['流動比率'] >= 200:
                strengths.append(f"高い流動比率（{safety['流動比率']:.2f}%）- 短期的な支払能力が高い")
            elif safety.get('流動比率', 0) and safety['流動比率'] < 100:
                weaknesses.append(f"低い流動比率（{safety['流動比率']:.2f}%）- 短期的な資金繰りに懸念")

        # 効率性の評価
        if '効率性' in self.analysis_results:
            efficiency = self.analysis_results['効率性']

            if efficiency.get('総資産回転率', 0) and efficiency['総資産回転率'] >= 1.5:
                strengths.append(f"高い総資産回転率（{efficiency['総資産回転率']:.2f}回）- 資産を効率的に活用")
            elif efficiency.get('総資産回転率', 0) and efficiency['総資産回転率'] < 0.5:
                weaknesses.append(f"低い総資産回転率（{efficiency['総資産回転率']:.2f}回）- 資産活用の効率化が必要")

        # 強みと弱みがない場合のデフォルトメッセージ
        if not strengths:
            strengths.append('特筆すべき強みは検出されませんでした')
        if not weaknesses:
            weaknesses.append('特筆すべき弱みは検出されませんでした')

        return strengths, weaknesses

    def get_investment_points(self) -> List[str]:
        """
        投資判断のポイントを取得

        Returns:
            投資判断ポイントのリスト
        """
        points = []

        # スコアに基づくアドバイス
        if self.total_score >= 65:
            points.append('✅ 総合的に優良な財務状態です')
            points.append('✅ 投資対象として検討する価値があります')
        elif self.total_score >= 50:
            points.append('⚠️ 財務状態は標準的なレベルです')
            points.append('⚠️ 他の投資機会と比較検討することをお勧めします')
        else:
            points.append('❌ 財務状態に課題があります')
            points.append('❌ 投資には慎重な判断が必要です')

        # カテゴリ別のアドバイス
        if self.scores.get('収益性', 0) < 50:
            points.append('📉 収益性の改善余地があります - 経営戦略を確認してください')

        if self.scores.get('安全性', 0) < 50:
            points.append('⚠️ 財務安全性に懸念があります - リスク管理を重視してください')

        if self.scores.get('効率性', 0) < 50:
            points.append('📊 資産活用の効率性に改善の余地があります')

        # ポジティブなポイント
        if self.scores.get('収益性', 0) >= 70:
            points.append('💰 優れた収益性を示しています')

        if self.scores.get('安全性', 0) >= 70:
            points.append('🛡️ 財務基盤が安定しています')

        return points
