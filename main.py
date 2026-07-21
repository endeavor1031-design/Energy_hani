from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


# =========================================================
# 기본 설정
# =========================================================
st.set_page_config(
    page_title="국가 온실가스 배출량 대시보드",
    page_icon="🌱",
    layout="wide",
)


# app.py와 같은 폴더에 있는 CSV 파일명
DATA_FILE = (
    "기후에너지환경부 온실가스종합정보센터_"
    "국가 온실가스 인벤토리 배출량_20251229.csv"
)


# =========================================================
# 데이터 불러오기
# =========================================================
@st.cache_data
def load_data(file_path: Path) -> pd.DataFrame:
    """
    CSV 파일을 읽습니다.

    우선 UTF-8 형식으로 불러오고,
    실패하면 CP949 형식으로 다시 시도합니다.
    """
    try:
        df = pd.read_csv(
            file_path,
            encoding="utf-8-sig",
        )

    except UnicodeDecodeError:
        df = pd.read_csv(
            file_path,
            encoding="cp949",
        )

    # 열 이름 앞뒤 공백 제거
    df.columns = [
        str(column).strip()
        for column in df.columns
    ]

    return df


def prepare_data(df: pd.DataFrame):
    """
    데이터 전처리 함수

    1. 첫 번째 열을 분야명으로 사용
    2. 연도 열을 숫자로 변환
    3. NO, -, 공백 등을 결측값으로 처리
    4. Plotly 그래프용 긴 형식 데이터로 변환
    """
    df = df.copy()

    category_column = df.columns[0]

    # 분야명 정리
    df[category_column] = (
        df[category_column]
        .astype(str)
        .str.strip()
    )

    # 열 이름이 숫자로만 이루어진 경우 연도 열로 판단
    year_columns = [
        column
        for column in df.columns
        if str(column).strip().isdigit()
    ]

    if not year_columns:
        raise ValueError(
            "연도 형식의 열을 찾을 수 없습니다."
        )

    # 연도별 배출량 숫자 변환
    for column in year_columns:
        df[column] = pd.to_numeric(
            df[column]
            .astype(str)
            .str.replace(",", "", regex=False)
            .str.strip()
            .replace(
                {
                    "NO": None,
                    "-": None,
                    "": None,
                    "nan": None,
                }
            ),
            errors="coerce",
        )

    # 가로형 데이터를 세로형 데이터로 변환
    long_df = df.melt(
        id_vars=[category_column],
        value_vars=year_columns,
        var_name="연도",
        value_name="배출량",
    )

    long_df = long_df.rename(
        columns={
            category_column: "에너지원"
        }
    )

    long_df["연도"] = pd.to_numeric(
        long_df["연도"],
        errors="coerce",
    )

    long_df = long_df.dropna(
        subset=["연도"]
    )

    long_df["연도"] = (
        long_df["연도"]
        .astype(int)
    )

    return df, long_df, year_columns


# =========================================================
# CSV 파일 경로 설정
# =========================================================
# 현재 app.py가 있는 폴더
BASE_DIR = Path(__file__).resolve().parent

# app.py와 같은 폴더의 CSV 파일
CSV_PATH = BASE_DIR / DATA_FILE


# =========================================================
# 웹앱 제목
# =========================================================
st.title(
    "🌱 국가 온실가스 배출량 대시보드"
)

st.caption(
    "국가 온실가스 인벤토리 자료에서 원하는 에너지원 또는 "
    "배출 분야를 선택하여 연도별 배출량 추이를 비교할 수 있습니다."
)


# =========================================================
# CSV 파일 존재 여부 확인
# =========================================================
if not CSV_PATH.exists():
    st.error(
        "데이터 파일을 찾을 수 없습니다."
    )

    st.markdown(
        "GitHub 저장소에서 `app.py`와 같은 폴더에 "
        "다음 CSV 파일을 넣어주세요."
    )

    st.code(
        DATA_FILE,
        language="text",
    )

    st.stop()


# =========================================================
# 데이터 불러오기 및 전처리
# =========================================================
try:
    raw_df = load_data(CSV_PATH)

    df, long_df, year_columns = prepare_data(
        raw_df
    )

except Exception as error:
    st.error(
        f"데이터를 불러오는 중 오류가 발생했습니다: {error}"
    )

    st.stop()


# =========================================================
# 기본 정보 생성
# =========================================================
category_column = df.columns[0]

all_categories = (
    df[category_column]
    .dropna()
    .astype(str)
    .drop_duplicates()
    .tolist()
)

min_year = min(
    int(year)
    for year in year_columns
)

max_year = max(
    int(year)
    for year in year_columns
)


# 처음 웹앱 실행 시 기본 선택 항목
preferred_defaults = [
    "총배출량(kt CO2-eq)",
    "순배출량",
    "에너지",
]

default_categories = [
    item
    for item in preferred_defaults
    if item in all_categories
]

# 기본값을 찾지 못한 경우 첫 번째 항목 선택
if not default_categories:
    default_categories = all_categories[:1]


# =========================================================
# 사이드바 설정
# =========================================================
with st.sidebar:
    st.header(
        "조회 조건"
    )

    search_keyword = st.text_input(
        "에너지원·분야 검색",
        placeholder="예: 에너지, 수송, 철강, 폐기물",
        help=(
            "입력한 단어가 포함된 항목만 "
            "아래 선택 목록에 표시됩니다."
        ),
    ).strip()

    # 검색어가 있으면 해당 항목만 표시
    if search_keyword:
        search_results = [
            item
            for item in all_categories
            if search_keyword.lower()
            in item.lower()
        ]

    else:
        search_results = all_categories

    # 검색 결과가 없으면 전체 목록 표시
    if not search_results:
        st.warning(
            "검색 결과가 없어 전체 항목을 표시합니다."
        )

        search_results = all_categories

    available_defaults = [
        item
        for item in default_categories
        if item in search_results
    ]

    selected_categories = st.multiselect(
        "에너지원·분야 선택",
        options=search_results,
        default=available_defaults,
        help=(
            "여러 항목을 선택하면 하나의 "
            "꺾은선 그래프에서 함께 비교됩니다."
        ),
    )

    year_range = st.slider(
        "조회 연도",
        min_value=min_year,
        max_value=max_year,
        value=(
            min_year,
            max_year,
        ),
        step=1,
    )

    unit = st.radio(
        "표시 단위",
        options=[
            "kt CO₂-eq",
            "Mt CO₂-eq",
        ],
        horizontal=True,
    )

    show_markers = st.checkbox(
        "데이터 점 표시",
        value=True,
    )

    show_labels = st.checkbox(
        "그래프에 수치 표시",
        value=False,
    )


# =========================================================
# 선택 항목 확인
# =========================================================
if not selected_categories:
    st.info(
        "왼쪽 사이드바에서 에너지원 또는 "
        "배출 분야를 하나 이상 선택해주세요."
    )

    st.stop()


# =========================================================
# 선택 데이터 필터링
# =========================================================
filtered_df = long_df[
    long_df["에너지원"].isin(
        selected_categories
    )
    & long_df["연도"].between(
        year_range[0],
        year_range[1],
    )
].copy()


# 단위 변환
if unit == "Mt CO₂-eq":
    filtered_df["표시값"] = (
        filtered_df["배출량"] / 1000
    )

else:
    filtered_df["표시값"] = (
        filtered_df["배출량"]
    )


# 숫자 데이터가 없는 행 제거
filtered_df = filtered_df.dropna(
    subset=["표시값"]
)


if filtered_df.empty:
    st.warning(
        "선택한 조건에 표시할 숫자 데이터가 없습니다."
    )

    st.stop()


# =========================================================
# 요약 정보
# =========================================================
latest_year = int(
    filtered_df["연도"].max()
)

latest_values = filtered_df[
    filtered_df["연도"] == latest_year
].copy()


metric1, metric2, metric3, metric4 = st.columns(4)

metric1.metric(
    "전체 항목",
    f"{len(all_categories):,}개",
)

metric2.metric(
    "선택 항목",
    f"{len(selected_categories):,}개",
)

metric3.metric(
    "조회 기간",
    f"{year_range[0]}–{year_range[1]}",
)

metric4.metric(
    "최근 표시 연도",
    str(latest_year),
)


# =========================================================
# Plotly 꺾은선 그래프
# =========================================================
st.subheader(
    "연도별 온실가스 배출량 추이"
)


fig = px.line(
    filtered_df,
    x="연도",
    y="표시값",
    color="에너지원",
    markers=show_markers,
    text=(
        "표시값"
        if show_labels
        else None
    ),
)


fig.update_traces(
    line={
        "width": 3,
    },
    marker={
        "size": 7,
    },
    texttemplate=(
        "%{text:,.1f}"
        if show_labels
        else None
    ),
    textposition="top center",
    hovertemplate=(
        "<b>%{fullData.name}</b><br>"
        "연도: %{x}<br>"
        f"배출량: %{{y:,.2f}} {unit}"
        "<extra></extra>"
    ),
)


fig.update_layout(
    height=620,
    xaxis_title="연도",
    yaxis_title=f"배출량 ({unit})",
    hovermode="x unified",
    legend_title_text="에너지원·분야",
    legend={
        "orientation": "h",
        "yanchor": "bottom",
        "y": 1.02,
        "xanchor": "left",
        "x": 0,
    },
    margin={
        "left": 20,
        "right": 20,
        "top": 80,
        "bottom": 20,
    },
)


# 연도 범위에 따라 눈금 간격 자동 설정
year_interval = max(
    1,
    (year_range[1] - year_range[0]) // 12,
)


fig.update_xaxes(
    dtick=year_interval,
    showgrid=True,
)


fig.update_yaxes(
    showgrid=True,
    rangemode="tozero",
    tickformat=",.0f",
)


st.plotly_chart(
    fig,
    use_container_width=True,
)


# =========================================================
# 최근 연도 항목 비교 그래프
# =========================================================
st.subheader(
    f"{latest_year}년 선택 항목 비교"
)


latest_values = latest_values.sort_values(
    "표시값",
    ascending=True,
)


bar_fig = px.bar(
    latest_values,
    x="표시값",
    y="에너지원",
    orientation="h",
    text="표시값",
)


bar_fig.update_traces(
    texttemplate="%{text:,.1f}",
    textposition="outside",
    hovertemplate=(
        "<b>%{y}</b><br>"
        f"배출량: %{{x:,.2f}} {unit}"
        "<extra></extra>"
    ),
)


bar_fig.update_layout(
    height=max(
        350,
        65 * len(latest_values),
    ),
    xaxis_title=f"배출량 ({unit})",
    yaxis_title="",
    margin={
        "left": 20,
        "right": 80,
        "top": 20,
        "bottom": 20,
    },
)


st.plotly_chart(
    bar_fig,
    use_container_width=True,
)


# =========================================================
# 선택 데이터 표
# =========================================================
st.subheader(
    "선택 데이터"
)


pivot_df = filtered_df.pivot_table(
    index="연도",
    columns="에너지원",
    values="표시값",
    aggfunc="first",
).sort_index()


st.dataframe(
    pivot_df.style.format(
        "{:,.2f}"
    ),
    use_container_width=True,
)


# =========================================================
# CSV 다운로드
# =========================================================
csv_bytes = (
    pivot_df
    .to_csv(
        encoding="utf-8-sig"
    )
    .encode("utf-8-sig")
)


st.download_button(
    label="선택 데이터 CSV 다운로드",
    data=csv_bytes,
    file_name="선택_온실가스_배출량.csv",
    mime="text/csv",
)


# =========================================================
# head() 결과
# =========================================================
with st.expander(
    "head() 결과 보기"
):
    st.dataframe(
        df.head(),
        use_container_width=True,
    )


# =========================================================
# describe() 결과
# =========================================================
with st.expander(
    "describe() 결과 보기"
):
    numeric_df = df[
        year_columns
    ].apply(
        pd.to_numeric,
        errors="coerce",
    )

    describe_df = (
        numeric_df
        .describe()
        .round(2)
    )

    st.dataframe(
        describe_df,
        use_container_width=True,
    )


# =========================================================
# 원본 데이터
# =========================================================
with st.expander(
    "원본 데이터 전체 보기"
):
    st.dataframe(
        df,
        use_container_width=True,
    )


st.caption(
    "자료: 기후에너지환경부 온실가스종합정보센터 "
    "국가 온실가스 인벤토리"
)
