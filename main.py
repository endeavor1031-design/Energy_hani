from pathlib import Path
import unicodedata

import pandas as pd
import plotly.express as px
import streamlit as st


# =========================================================
# Streamlit 기본 설정
# =========================================================
st.set_page_config(
    page_title="국가 온실가스 배출량 대시보드",
    page_icon="🌱",
    layout="wide",
)


# =========================================================
# CSV 파일 찾기
# =========================================================
BASE_DIR = Path(__file__).resolve().parent

EXPECTED_FILE_NAME = (
    "기후에너지환경부 온실가스종합정보센터_"
    "국가 온실가스 인벤토리 배출량_20251229.csv"
)


def normalize_text(text: str) -> str:
    """
    macOS, GitHub, Linux 사이의 한글 유니코드 차이를 줄이기 위해
    파일명을 NFC 방식으로 정규화합니다.
    """
    return unicodedata.normalize("NFC", str(text)).strip()


def find_csv_file() -> Path | None:
    """
    다음 순서로 CSV 파일을 찾습니다.

    1. 정확한 파일명
    2. 유니코드 정규화 후 같은 파일명
    3. 주요 키워드가 들어간 CSV
    4. 폴더에 CSV가 하나뿐이라면 해당 CSV
    """
    exact_path = BASE_DIR / EXPECTED_FILE_NAME

    if exact_path.exists():
        return exact_path

    csv_files = list(BASE_DIR.glob("*.csv"))

    expected_normalized = normalize_text(EXPECTED_FILE_NAME)

    # 유니코드 정규화 후 파일명 비교
    for csv_file in csv_files:
        if normalize_text(csv_file.name) == expected_normalized:
            return csv_file

    # 주요 키워드로 검색
    keywords = [
        "온실가스",
        "인벤토리",
        "배출량",
        "20251229",
    ]

    for csv_file in csv_files:
        normalized_name = normalize_text(csv_file.name)

        if all(
            keyword in normalized_name
            for keyword in keywords
        ):
            return csv_file

    # 폴더에 CSV 파일이 하나뿐이면 자동 선택
    if len(csv_files) == 1:
        return csv_files[0]

    return None


# =========================================================
# 데이터 불러오기
# =========================================================
@st.cache_data
def load_data(file_path: str) -> pd.DataFrame:
    """
    CSV 파일을 UTF-8, CP949 순서로 읽습니다.
    """
    encodings = [
        "utf-8-sig",
        "utf-8",
        "cp949",
        "euc-kr",
    ]

    last_error = None

    for encoding in encodings:
        try:
            return pd.read_csv(
                file_path,
                encoding=encoding,
            )

        except UnicodeDecodeError as error:
            last_error = error

    raise ValueError(
        f"CSV 인코딩을 확인할 수 없습니다: {last_error}"
    )


# =========================================================
# 데이터 전처리
# =========================================================
def prepare_data(df: pd.DataFrame):
    df = df.copy()

    # 열 이름 앞뒤 공백 제거
    df.columns = [
        str(column).strip()
        for column in df.columns
    ]

    if df.empty:
        raise ValueError(
            "CSV 파일에 데이터가 없습니다."
        )

    category_column = df.columns[0]

    # 첫 번째 열의 항목명 정리
    df[category_column] = (
        df[category_column]
        .astype(str)
        .str.strip()
    )

    # 숫자로 된 열 이름을 연도 열로 판단
    year_columns = [
        column
        for column in df.columns
        if str(column).strip().isdigit()
    ]

    if not year_columns:
        raise ValueError(
            "1990, 1991과 같은 연도 열을 찾을 수 없습니다."
        )

    # 배출량 데이터 숫자 변환
    for column in year_columns:
        df[column] = (
            df[column]
            .astype(str)
            .str.replace(",", "", regex=False)
            .str.strip()
            .replace(
                {
                    "NO": None,
                    "No": None,
                    "no": None,
                    "-": None,
                    "－": None,
                    "": None,
                    "nan": None,
                    "NaN": None,
                }
            )
        )

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce",
        )

    # Plotly 그래프용 긴 형식으로 변환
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

    long_df["연도"] = long_df["연도"].astype(int)

    return (
        df,
        long_df,
        year_columns,
        category_column,
    )


# =========================================================
# 웹앱 제목
# =========================================================
st.title(
    "🌱 국가 온실가스 배출량 대시보드"
)

st.caption(
    "국가 온실가스 인벤토리 자료에서 원하는 에너지원 또는 "
    "배출 분야를 선택하여 연도별 배출량 추이를 비교합니다."
)


# =========================================================
# CSV 파일 검색
# =========================================================
CSV_PATH = find_csv_file()


if CSV_PATH is None:
    st.error(
        "데이터 파일을 찾을 수 없습니다."
    )

    st.write(
        "`app.py`와 같은 GitHub 폴더에 CSV 파일을 넣어주세요."
    )

    st.code(
        EXPECTED_FILE_NAME,
        language="text",
    )

    found_files = [
        file.name
        for file in BASE_DIR.iterdir()
        if file.is_file()
    ]

    if found_files:
        st.write(
            "현재 앱 폴더에서 확인된 파일"
        )

        st.code(
            "\n".join(found_files),
            language="text",
        )

    st.stop()


# =========================================================
# 데이터 읽기
# =========================================================
try:
    raw_df = load_data(
        str(CSV_PATH)
    )

    (
        df,
        long_df,
        year_columns,
        category_column,
    ) = prepare_data(raw_df)

except Exception as error:
    st.error(
        f"데이터 처리 중 오류가 발생했습니다: {error}"
    )

    st.stop()


st.success(
    f"데이터 파일을 불러왔습니다: {CSV_PATH.name}"
)


# =========================================================
# 기본 데이터 정보
# =========================================================
all_categories = (
    df[category_column]
    .dropna()
    .astype(str)
    .loc[
        lambda series:
        ~series.str.lower().isin(
            ["nan", "none", ""]
        )
    ]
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


if not default_categories:
    default_categories = all_categories[:1]


# =========================================================
# 사이드바
# =========================================================
with st.sidebar:
    st.header(
        "조회 조건"
    )

    st.caption(
        f"사용 파일: {CSV_PATH.name}"
    )

    search_keyword = st.text_input(
        "에너지원·분야 검색",
        placeholder="예: 에너지, 수송, 철강, 폐기물",
    ).strip()

    if search_keyword:
        search_results = [
            category
            for category in all_categories
            if search_keyword.lower()
            in category.lower()
        ]

    else:
        search_results = all_categories

    if not search_results:
        st.warning(
            "검색 결과가 없습니다."
        )

        search_results = all_categories

    available_defaults = [
        category
        for category in default_categories
        if category in search_results
    ]

    selected_categories = st.multiselect(
        "에너지원·분야 선택",
        options=search_results,
        default=available_defaults,
        help="여러 항목을 동시에 선택할 수 있습니다.",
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
# 선택 여부 확인
# =========================================================
if not selected_categories:
    st.info(
        "사이드바에서 에너지원 또는 배출 분야를 "
        "하나 이상 선택해주세요."
    )

    st.stop()


# =========================================================
# 데이터 필터링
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


if unit == "Mt CO₂-eq":
    filtered_df["표시값"] = (
        filtered_df["배출량"] / 1000
    )

else:
    filtered_df["표시값"] = (
        filtered_df["배출량"]
    )


filtered_df = filtered_df.dropna(
    subset=["표시값"]
)


if filtered_df.empty:
    st.warning(
        "선택한 조건에 표시할 숫자 데이터가 없습니다."
    )

    st.stop()


# =========================================================
# 요약 지표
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
# 꺾은선 그래프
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
# 최신 연도 막대그래프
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
download_data = pivot_df.to_csv(
    encoding="utf-8-sig"
).encode(
    "utf-8-sig"
)


st.download_button(
    label="선택 데이터 CSV 다운로드",
    data=download_data,
    file_name="선택_온실가스_배출량.csv",
    mime="text/csv",
)


# =========================================================
# head()
# =========================================================
with st.expander(
    "head() 결과 보기"
):
    st.dataframe(
        df.head(),
        use_container_width=True,
    )


# =========================================================
# describe()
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

    st.dataframe(
        numeric_df.describe().round(2),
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
