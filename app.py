
import streamlit as st
import pandas as pd

# -------------------------
# 1. 웹페이지 기본 설정
# -------------------------
st.set_page_config(
    page_title="동탄 버스 배차 개선 시뮬레이터",
    page_icon="🚌",
    layout="wide"
)

st.title("🚌 동탄 버스 배차 개선 시뮬레이터")
st.write(
    "한정된 교통 자원을 어떻게 배분해야 "
    "대중교통 접근성을 개선할 수 있을까요?"
)

st.info(
    "아래 기본 숫자는 프로그램 작동을 위한 예시입니다. "
    "1차 프로젝트에서 조사한 실제 배차 간격으로 수정해 주세요."
)

st.divider()

# -------------------------
# 2. 노선 데이터 입력
# -------------------------
st.subheader("1. 노선별 배차 간격 입력")

data = pd.DataFrame({
    "노선": ["분석 노선 A", "분석 노선 B"],
    "기존 배차 간격(분)": [20, 30],
    "개선 후 배차 간격(분)": [15, 20]
})

edited_data = st.data_editor(
    data,
    num_rows="dynamic",
    use_container_width=True,
    column_config={
        "노선": st.column_config.TextColumn(
            "노선 이름"
        ),
        "기존 배차 간격(분)": st.column_config.NumberColumn(
            "기존 배차 간격(분)",
            min_value=1,
            step=1
        ),
        "개선 후 배차 간격(분)": st.column_config.NumberColumn(
            "개선 후 배차 간격(분)",
            min_value=1,
            step=1
        )
    }
)

st.caption(
    "노선 이름과 배차 간격을 직접 수정할 수 있습니다. "
    "배차 간격은 분 단위로 입력합니다."
)

# -------------------------
# 3. 데이터 계산
# -------------------------
st.divider()
st.subheader("2. 배차 개선 효과 분석")

if edited_data.empty:
    st.warning("분석할 노선을 하나 이상 입력해 주세요.")

else:
    result = edited_data.copy()

    result["기존 배차 간격(분)"] = pd.to_numeric(
        result["기존 배차 간격(분)"],
        errors="coerce"
    )

    result["개선 후 배차 간격(분)"] = pd.to_numeric(
        result["개선 후 배차 간격(분)"],
        errors="coerce"
    )

    valid = (
        result["기존 배차 간격(분)"].notna()
        & result["개선 후 배차 간격(분)"].notna()
        & (result["기존 배차 간격(분)"] > 0)
        & (result["개선 후 배차 간격(분)"] > 0)
    )

    result = result[valid].copy()

    if result.empty:
        st.warning("배차 간격을 1 이상의 숫자로 입력해 주세요.")

    else:
        # 예상 대기시간 = 배차 간격 / 2
        result["기존 예상 대기시간(분)"] = (
            result["기존 배차 간격(분)"] / 2
        )

        result["개선 후 예상 대기시간(분)"] = (
            result["개선 후 배차 간격(분)"] / 2
        )

        # 대기시간 감소량
        result["대기시간 감소(분)"] = (
            result["기존 예상 대기시간(분)"]
            - result["개선 후 예상 대기시간(분)"]
        )

        # 대기시간 감소율
        result["감소율(%)"] = (
            result["대기시간 감소(분)"]
            / result["기존 예상 대기시간(분)"]
            * 100
        )

        # -------------------------
        # 4. 주요 분석 결과 표시
        # -------------------------
        col1, col2, col3 = st.columns(3)

        col1.metric(
            "기존 평균 예상 대기시간",
            f"{result['기존 예상 대기시간(분)'].mean():.1f}분"
        )

        col2.metric(
            "개선 후 평균 예상 대기시간",
            f"{result['개선 후 예상 대기시간(분)'].mean():.1f}분"
        )

        col3.metric(
            "평균 대기시간 감소",
            f"{result['대기시간 감소(분)'].mean():.1f}분"
        )

        st.divider()

        # -------------------------
        # 5. 노선별 결과 표
        # -------------------------
        st.subheader("3. 노선별 분석 결과")

        show_columns = [
            "노선",
            "기존 예상 대기시간(분)",
            "개선 후 예상 대기시간(분)",
            "대기시간 감소(분)",
            "감소율(%)"
        ]

        display_result = result[show_columns].copy()

        st.dataframe(
            display_result.round(1),
            use_container_width=True,
            hide_index=True
        )

        # -------------------------
        # 6. 그래프
        # -------------------------
        st.divider()
        st.subheader("4. 개선 전후 예상 대기시간 비교")

        chart_data = result.set_index("노선")[
            [
                "기존 예상 대기시간(분)",
                "개선 후 예상 대기시간(분)"
            ]
        ]

        st.bar_chart(chart_data)

        # -------------------------
        # 7. 분석 결과 해석
        # -------------------------
        st.divider()
        st.subheader("5. 분석 결과 해석")

        average_reduction = result["대기시간 감소(분)"].mean()

        if average_reduction > 0:
            st.success(
                f"입력한 시나리오에서는 노선당 평균 예상 대기시간이 "
                f"{average_reduction:.1f}분 감소합니다."
            )
        elif average_reduction < 0:
            st.warning(
                f"입력한 시나리오에서는 노선당 평균 예상 대기시간이 "
                f"{abs(average_reduction):.1f}분 증가합니다."
            )
        else:
            st.info("입력한 시나리오에서는 평균 대기시간 변화가 없습니다.")

        st.write(
            "이 결과는 배차 간격이 일정하고 승객이 무작위로 도착한다는 "
            "가정에 따른 예상값입니다. 실제 대기시간과는 차이가 있을 수 있습니다."
        )

        st.caption(
            "※ 여러 노선의 평균은 노선별 단순 평균입니다. "
            "승객 수에 따른 가중치는 반영하지 않았습니다."
        )

st.divider()
st.caption(
    "본 프로그램은 동탄 지역 대중교통 접근성 개선을 위한 "
    "교육·연구용 시뮬레이션입니다."
)