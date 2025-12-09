"""財務分析アプリケーション - Streamlit UI

財務書類をアップロードして経営分析を行い、投資判断の材料を提供します。
"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from src.parser import FinancialDocumentParser
from src.analyzer import FinancialAnalyzer
from src.investment_advisor import InvestmentAdvisor


def main():
    """メイン関数"""
    st.set_page_config(
        page_title="財務分析アプリ",
        page_icon="📊",
        layout="wide"
    )

    st.title("📊 財務分析アプリケーション")
    st.markdown("---")

    # サイドバー
    with st.sidebar:
        st.header("📁 ファイルアップロード")
        st.markdown("""
        財務データを含むファイルをアップロードしてください。

        **対応フォーマット:**
        - Excel (.xlsx, .xls)
        - PDF (.pdf)

        **必要なデータ:**
        - 貸借対照表（B/S）
        - 損益計算書（P/L）
        """)

        uploaded_file = st.file_uploader(
            "ファイルを選択",
            type=['xlsx', 'xls', 'pdf'],
            help="Excel または PDF ファイルをアップロードしてください"
        )

        st.markdown("---")

        # サンプルデータの使用オプション
        use_sample = st.checkbox("📝 サンプルデータを使用", value=False)

        st.markdown("---")
        st.markdown("### ℹ️ 使い方")
        st.markdown("""
        1. 財務書類をアップロード
        2. 自動で分析を実施
        3. 投資判断の材料を確認
        """)

    # メインコンテンツ
    parser = FinancialDocumentParser()

    # データの取得
    financial_data = None

    if use_sample:
        st.info("📝 サンプルデータを使用しています")
        financial_data = parser.create_sample_data()

    elif uploaded_file is not None:
        st.success(f"✅ ファイルをアップロードしました: {uploaded_file.name}")

        with st.spinner("ファイルを解析中..."):
            financial_data = parser.parse(uploaded_file, uploaded_file.name)

        if financial_data is None:
            st.error("❌ ファイルの解析に失敗しました。ファイル形式を確認してください。")
            return

    # データがある場合は分析を実行
    if financial_data:
        st.markdown("---")
        st.header("📈 分析結果")

        # タブで結果を表示
        tab1, tab2, tab3, tab4 = st.tabs([
            "📊 財務データ",
            "📈 財務分析",
            "💡 投資判断",
            "📉 グラフ"
        ])

        # タブ1: 財務データ
        with tab1:
            st.subheader("抽出された財務データ")
            df_data = pd.DataFrame([
                {"項目": key, "金額（円）": f"{value:,.0f}"}
                for key, value in financial_data.items()
            ])
            st.dataframe(df_data, use_container_width=True)

        # 財務分析の実行
        analyzer = FinancialAnalyzer(financial_data)
        analysis_results = analyzer.analyze()

        # タブ2: 財務分析
        with tab2:
            st.subheader("財務比率分析")

            # 収益性
            st.markdown("#### 📊 収益性分析")
            if '収益性' in analysis_results:
                profitability = analysis_results['収益性']
                cols = st.columns(len([k for k, v in profitability.items() if v is not None]))

                col_idx = 0
                for metric, value in profitability.items():
                    if value is not None:
                        evaluation = analyzer.get_evaluation(metric, value)
                        with cols[col_idx]:
                            st.metric(
                                label=metric,
                                value=f"{value:.2f}%",
                                help=f"評価: {evaluation}"
                            )
                            st.caption(f"評価: {evaluation}")
                        col_idx += 1

            # 安全性
            st.markdown("#### 🛡️ 安全性分析")
            if '安全性' in analysis_results:
                safety = analysis_results['安全性']
                cols = st.columns(len([k for k, v in safety.items() if v is not None]))

                col_idx = 0
                for metric, value in safety.items():
                    if value is not None:
                        evaluation = analyzer.get_evaluation(metric, value)
                        with cols[col_idx]:
                            st.metric(
                                label=metric,
                                value=f"{value:.2f}%",
                                help=f"評価: {evaluation}"
                            )
                            st.caption(f"評価: {evaluation}")
                        col_idx += 1

            # 効率性
            st.markdown("#### ⚡ 効率性分析")
            if '効率性' in analysis_results:
                efficiency = analysis_results['効率性']
                for metric, value in efficiency.items():
                    if value is not None:
                        evaluation = analyzer.get_evaluation(metric, value)
                        st.metric(
                            label=metric,
                            value=f"{value:.2f}回",
                            help=f"評価: {evaluation}"
                        )
                        st.caption(f"評価: {evaluation}")

        # 投資判断の実行
        advisor = InvestmentAdvisor(analysis_results)
        investment_evaluation = advisor.evaluate()

        # タブ3: 投資判断
        with tab3:
            st.subheader("投資判断アドバイス")

            # 総合スコアと推奨度
            col1, col2 = st.columns(2)

            with col1:
                st.markdown("### 📊 総合スコア")
                score = investment_evaluation['総合スコア']
                st.markdown(f"## {score:.1f} / 100")

                # プログレスバー
                st.progress(score / 100)

            with col2:
                st.markdown("### ⭐ 投資推奨度")
                recommendation = investment_evaluation['投資推奨度']
                st.markdown(f"## {recommendation}")

            st.markdown("---")

            # カテゴリ別スコア
            st.markdown("### 📈 カテゴリ別スコア")
            scores = investment_evaluation['スコア']

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("収益性", f"{scores['収益性']:.1f}/100")
            with col2:
                st.metric("安全性", f"{scores['安全性']:.1f}/100")
            with col3:
                st.metric("効率性", f"{scores['効率性']:.1f}/100")

            st.markdown("---")

            # 強みと弱み
            col1, col2 = st.columns(2)

            with col1:
                st.markdown("### ✅ 強み")
                strengths = investment_evaluation['強み']
                for strength in strengths:
                    st.success(strength)

            with col2:
                st.markdown("### ⚠️ 弱み")
                weaknesses = investment_evaluation['弱み']
                for weakness in weaknesses:
                    st.warning(weakness)

            st.markdown("---")

            # 投資判断のポイント
            st.markdown("### 💡 投資判断のポイント")
            points = advisor.get_investment_points()
            for point in points:
                st.info(point)

        # タブ4: グラフ
        with tab4:
            st.subheader("視覚的分析")

            # スコアのレーダーチャート
            st.markdown("#### 📊 総合評価レーダーチャート")
            categories = list(scores.keys())
            values = list(scores.values())

            fig_radar = go.Figure()
            fig_radar.add_trace(go.Scatterpolar(
                r=values,
                theta=categories,
                fill='toself',
                name='スコア'
            ))

            fig_radar.update_layout(
                polar=dict(
                    radialaxis=dict(
                        visible=True,
                        range=[0, 100]
                    )
                ),
                showlegend=False,
                height=500
            )

            st.plotly_chart(fig_radar, use_container_width=True)

            # 財務比率の棒グラフ
            st.markdown("#### 📊 財務比率一覧")

            all_ratios = []
            for category, metrics in analysis_results.items():
                for metric, value in metrics.items():
                    if value is not None:
                        all_ratios.append({
                            'カテゴリ': category,
                            '指標': metric,
                            '値': value
                        })

            if all_ratios:
                df_ratios = pd.DataFrame(all_ratios)

                fig_bar = px.bar(
                    df_ratios,
                    x='指標',
                    y='値',
                    color='カテゴリ',
                    title='財務比率一覧',
                    labels={'値': '値', '指標': '指標'},
                    height=500
                )

                st.plotly_chart(fig_bar, use_container_width=True)

    else:
        # データがない場合の表示
        st.info("👈 サイドバーからファイルをアップロードするか、サンプルデータを使用してください。")

        # 説明セクション
        st.markdown("---")
        st.header("🔍 このアプリについて")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown("### 📄 対応ファイル")
            st.markdown("""
            - Excel形式 (.xlsx, .xls)
            - PDF形式 (.pdf)

            財務諸表のデータが含まれているファイルをアップロードしてください。
            """)

        with col2:
            st.markdown("### 📊 分析内容")
            st.markdown("""
            - **収益性分析**: ROE, ROA, 利益率など
            - **安全性分析**: 流動比率, 自己資本比率など
            - **効率性分析**: 総資産回転率など
            """)

        with col3:
            st.markdown("### 💡 投資判断")
            st.markdown("""
            - 総合スコアの算出
            - 投資推奨度の判定
            - 強み・弱みの分析
            - 投資判断ポイントの提示
            """)


if __name__ == "__main__":
    main()
