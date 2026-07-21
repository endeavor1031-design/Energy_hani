from pathlib import Path
from textwrap import dedent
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
    initial_sidebar_state="expanded",
)


# =========================================================
# 데이터 파일 설정
# =========================================================
BASE_DIR = Path(__file__).resolve().parent

EXPECTED_FILE_NAME = (
    "기후에너지환경부 온실가스종합정보센터_"
    "국가 온실가스 인벤토리 배출량_20251229.csv"
)


# =========================================================
# CSS 디자인
# =========================================================
st.markdown(
    dedent(
        """
        <style>
        /* =====================================================
           전체 본문
        ===================================================== */
        html,
        body,
        [data-testid="stAppViewContainer"],
        .stApp {
            background: #ffffff !important;
        }

        [data-testid="stHeader"] {
            background: rgba(255, 255, 255, 0.96);
        }

        .block-container {
            max-width: 1450px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }

        /* =====================================================
           상단 대시보드 카드
        ===================================================== */
        .hero-card {
            width: 100%;
            box-sizing: border-box;
            padding: 30px 36px;
            margin-bottom: 25px;
            border-radius: 26px;
            background: linear-gradient(
                120deg,
                #4caf63 0%,
                #7acb39 50%,
                #ffe126 100%
            );
            box-shadow: 0 13px 32px rgba(57, 108, 47, 0.18);
        }

        .hero-title {
            margin: 0;
            color: #ffffff;
            font-size: 42px;
            font-weight: 900;
            line-height: 1.25;
            letter-spacing: -1.5px;
        }

        .hero-description {
            max-width: 950px;
            margin: 13px 0 0 0;
            color: rgba(255, 255, 255, 0.97);
            font-size: 16px;
            font-weight: 500;
            line-height: 1.75;
        }

        /* =====================================================
           사이드바 전체
        ===================================================== */
        section[data-testid="stSidebar"] {
            background: linear-gradient(
                180deg,
                #286f3a 0%,
                #4caf31 52%,
                #dfca13 100%
            );
        }

        section[data-testid="stSidebar"] > div {
            background: transparent;
        }

        section[data-testid="stSidebar"] h1,
        section[data-testid="stSidebar"] h2,
        section[data-testid="stSidebar"] h3,
        section[data-testid="stSidebar"] p,
        section[data-testid="stSidebar"] label {
            color: #ffffff !important;
        }

        section[data-testid="stSidebar"] input {
            color: #263238 !important;
            background-color: #ffffff !important;
        }

        section[data-testid="stSidebar"]
        div[data-baseweb="select"] > div {
            background-color: #ffffff;
            border-radius: 10px;
        }

        section[data-testid="stSidebar"]
        div[data-baseweb="select"] span {
            color: #263238 !important;
        }

        section[data-testid="stSidebar"]
        span[data-baseweb="tag"] {
            background-color: #ef4b55 !important;
        }

        section[data-testid="stSidebar"]
        span[data-baseweb="tag"] span {
            color: #ffffff !important;
        }

        section[data-testid="stSidebar"]
        div[data-testid="stCheckbox"] span {
            color: #ffffff !important;
        }

        section[data-testid="stSidebar"]
        div[data-testid="stRadio"] span {
            color: #ffffff !important;
        }

        /* =====================================================
           사이드바 회사 카드
        ===================================================== */
        .sidebar-company-card {
            margin-top: 52px;
            margin-bottom: 18px;
            padding: 20px;
            border: 1px solid rgba(255, 255, 255, 0.28);
            border-radius: 22px;
            background: linear-gradient(
                145deg,
                rgba(255, 255, 255, 0.23),
                rgba(255, 255, 255, 0.08)
            );
            box-shadow:
                0 12px 30px rgba(22, 45, 31, 0.22),
                inset 0 1px 0 rgba(255, 255, 255, 0.25);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
        }

        .sidebar-company-header {
            display: flex;
            align-items: center;
            gap: 13px;
        }

        .sidebar-company-icon {
            display: flex;
            align-items: center;
            justify-content: center;
            width: 62px;
            height: 62px;
            flex: 0 0 62px;
            border-radius: 19px;
            background: linear-gradient(
                135deg,
                #ff7c92 0%,
                #ffc06b 35%,
                #8b6cf3 68%,
                #4ea3ff 100%
            );
            box-shadow:
                0 8px 22px rgba(50, 44, 128, 0.30),
                inset 0 1px 0 rgba(255, 255, 255, 0.50);
            color: #ffffff;
            font-size: 27px;
            font-weight: 900;
        }

        .sidebar-company-name {
            margin: 0;
            color: #ffffff;
            font-size: 27px;
            font-weight: 900;
            line-height: 1;
            letter-spacing: -1px;
        }

        .sidebar-company-tagline {
            margin-top: 7px;
            color: rgba(255, 255, 255, 0.89);
            font-size: 10px;
            font-weight: 800;
            line-height: 1.4;
            letter-spacing: 0.5px;
        }

        .sidebar-company-divider {
            height: 1px;
            margin: 18px 0 15px 0;
            background: rgba(255, 255, 255, 0.22);
        }

        .sidebar-company-description {
            margin: 0;
            color: rgba(255, 255, 255, 0.94);
            font-size: 13px;
            line-height: 1.7;
            word-break: keep-all;
        }

        .sidebar-company-copy {
            margin-top: 14px;
            color: rgba(255, 255, 255, 0.64);
            font-size: 10px;
        }

        /* =====================================================
           메트릭 카드
        ===================================================== */
        div[data-testid="stMetric"] {
            min-height: 118px;
            padding: 19px 21px;
            background: #ffffff;
            border: 1px solid #dce9d8;
            border-radius: 18px;
            box-shadow: 0 7px 20px rgba(48, 93, 42, 0.08);
        }

        div[data-testid="stMetricLabel"] {
            color: #526357;
            font-weight: 700;
        }

        div[data-testid="stMetricValue"] {
            color: #174f2b;
            font-weight: 850;
        }

        /* =====================================================
           본문
        ===================================================== */
        h1,
        h2,
        h3 {
            color: #2b3038;
        }

        div[data-testid="stPlotlyChart"] {
            background: #ffffff;
            border: 1px solid #e6ebe4;
            border-radius: 17px;
            padding: 6px;
            box-shadow: 0 5px 18px rgba(53, 86, 45, 0.05);
        }

        /* =====================================================
           탭
        ===================================================== */
        div[data-baseweb="tab-list"] {
            gap: 14px;
            border-bottom: 1px solid #e5e9e3;
        }

        button[data-baseweb="tab"] {
            color: #59605b;
            font-weight: 750;
            padding-left: 8px;
            padding-right: 8px;
        }

        button[data-baseweb="tab"][aria-selected="true"] {
            color: #24743a;
            border-bottom-color: #ef4b55;
        }

        /* =====================================================
           데이터 표
        ===================================================== */
        div[data-testid="stDataFrame"] {
            border: 1px solid #e3e8e1;
            border-radius: 14px;
            overflow: hidden;
        }

        /* =====================================================
           다운로드 버튼
        ===================================================== */
        div.stDownloadButton > button {
            width: 100%;
            min-height: 46px;
            border: none;
            border-radius: 12px;
            background: linear-gradient(
                90deg,
                #278b45,
                #76b82a,
                #d4b900
            );
            color: #ffffff;
            font-weight: 800;
            box-shadow: 0 6px 15px rgba(53, 119, 45, 0.15);
        }

        div.stDownloadButton > button:hover {
            border: none;
            color: #ffffff;
            transform: translateY(-1px);
        }

        /* =====================================================
           모바일
        ===================================================== */
        @media (max-width: 768px) {
            .block-container {
                padding-top: 1.2rem;
                padding-left: 1rem;
                padding-right: 1rem;
            }

            .hero-card {
                padding: 24px 21px;
                border-radius: 20px;
            }

            .hero-title {
                font-size: 29px;
            }

            .hero-description {
                font-size: 14px;
            }

            .sidebar-company-card {
                margin-top: 35px;
                padding: 17px;
            }

            .sidebar-company-name {
                font-size: 23px;
            }
        }
        </style>
        """
    ),
    unsafe_allow_html=True,
)


# =========================================================
# 파일명 정규화
# =========================================================
def normalize_text(text: str) -> str:
    """
    macOS와 Streamlit Cloud Linux 사이의
    한글 파일명 유니코드 차이를 보정합니다.
    """
    return unicodedata.normalize(
        "NFC",
        str(text),
    ).strip()


# =========================================================
# CSV 파일 찾기
# =========================================================
def find_csv_file():
    """
    main.py와 같은 폴더에서 CSV 파일을 찾습니다.

    검색 순서
    1. 정확한 파일명
    2. 유니코드 정규화 후 비교
    3. 주요 키워드 검색
    4. CSV 파일이 하나라면 자동 선택
    """
    exact_path = BASE_DIR / EXPECTED_FILE_NAME

    if exact_path.exists():
        return exact_path

    csv_files = sorted(
        BASE_DIR.glob("*.csv")
    )

    expected_normalized = normalize_text(
        EXPECTED_FILE_NAME
    )

    for csv_file in csv_files:
        if (
            normalize_text(csv_file.name)
            == expected_normalized
        ):
            return csv_file

    keywords = [
        "온실가스",
        "인벤토리",
        "배출량",
        "20251229",
    ]

    for csv_file in csv_files:
        normalized_name = normalize_text(
            csv_file.name
        )

        if all(
            keyword in normalized_name
            for keyword in keywords
        ):
            return csv_file

    if len(csv_files) == 1:
        return csv_files[0]

    return None


# =========================================================
# 데이터 불러오기
# =========================================================
@st.cache_data
def load_data(file_path: str) -> pd.DataFrame:
    """
    여러 인코딩을 순서대로 시도합니다.
    """
    encodings = [
        "utf-8-sig",
        "utf-8",
        "cp949",
        "euc-kr",
    ]

    errors = []

    for encoding in encodings:
        try:
            return pd.read_csv(
                file_path,
                encoding=encoding,
            )

        except UnicodeDecodeError as error:
            errors.append(
                f"{encoding}: {error}"
            )

    raise ValueError(
        "CSV 파일의 인코딩을 확인할 수 없습니다.\n"
        + "\n".join(errors)
    )


# =========================================================
# 데이터 전처리
# =========================================================
def prepare_data(raw_df: pd.DataFrame):
    """
    국가 온실가스 인벤토리 데이터를
    Plotly용 긴 형식으로 변환합니다.
    """
    df = raw_df.copy()

    if df.empty:
        raise ValueError(
            "CSV 파일에 데이터가 없습니다."
        )

    df.columns = [
        str(column).strip()
        for column in df.columns
    ]

    category_column = df.columns[0]

    df[category_column] = (
        df[category_column]
        .astype(str)
        .str.strip()
    )

    year_columns = [
        column
        for column in df.columns
        if str(column).strip().isdigit()
    ]

    if not year_columns:
        raise ValueError(
            "1990, 1991과 같은 연도 열을 찾지 못했습니다."
        )

    missing_values = {
        "NO": None,
        "No": None,
        "no": None,
        "-": None,
        "－": None,
        "": None,
        "nan": None,
        "NaN": None,
        "NAN": None,
    }

    for column in year_columns:
        cleaned_series = (
            df[column]
            .astype(str)
            .str.replace(
                ",",
                "",
                regex=False,
            )
            .str.strip()
            .replace(missing_values)
        )

        df[column] = pd.to_numeric(
            cleaned_series,
            errors="coerce",
        )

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

    long_df["배출량"] = pd.to_numeric(
        long_df["배출량"],
        errors="coerce",
    )

    long_df = long_df.dropna(
        subset=["연도"]
    )

    long_df["연도"] = (
        long_df["연도"]
        .astype(int)
    )

    return (
        df,
        long_df,
        year_columns,
        category_column,
    )


# =========================================================
# 꺾은선 그래프
# =========================================================
def create_line_chart(
    chart_df: pd.DataFrame,
    selected_unit: str,
    show_markers: bool,
    show_labels: bool,
    start_year: int,
    end_year: int,
):
    fig = px.line(
        chart_df,
        x="연도",
        y="표시값",
        color="에너지원",
        markers=show_markers,
        text=(
            "표시값"
            if show_labels
            else None
        ),
        color_discrete_sequence=[
            "#176b3a",
            "#2f8f46",
            "#5da937",
            "#83b72c",
            "#aebc1b",
            "#d3b90e",
            "#efc522",
            "#6e9130",
        ],
    )

    trace_mode = "lines"

    if show_markers:
        trace_mode += "+markers"

    if show_labels:
        trace_mode += "+text"

    fig.update_traces(
        mode=trace_mode,
        line=dict(
            width=3,
        ),
        marker=dict(
            size=7,
        ),
        texttemplate=(
            "%{text:,.1f}"
            if show_labels
            else None
        ),
        textposition="top center",
        hovertemplate=(
            "<b>%{fullData.name}</b><br>"
            "연도: %{x}<br>"
            f"배출량: %{{y:,.2f}} {selected_unit}"
            "<extra></extra>"
        ),
    )

    year_span = end_year - start_year

    if year_span <= 12:
        year_interval = 1
    elif year_span <= 24:
        year_interval = 2
    else:
        year_interval = 3

    fig.update_layout(
        height=620,
        xaxis_title="연도",
        yaxis_title=f"배출량 ({selected_unit})",
        hovermode="x unified",
        legend_title_text="에너지원·배출 분야",
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        margin=dict(
            l=25,
            r=25,
            t=75,
            b=30,
        ),
        font=dict(
            family="Arial, sans-serif",
            color="#2d3730",
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.03,
            xanchor="left",
            x=0,
        ),
    )

    fig.update_xaxes(
        showgrid=True,
        gridcolor="rgba(80,120,70,0.13)",
        linecolor="rgba(70,100,65,0.30)",
        tickmode="linear",
        dtick=year_interval,
        zeroline=False,
    )

    fig.update_yaxes(
        showgrid=True,
        gridcolor="rgba(80,120,70,0.13)",
        linecolor="rgba(70,100,65,0.30)",
        rangemode="tozero",
        tickformat=",",
        zeroline=False,
    )

    return fig


# =========================================================
# 막대그래프
# =========================================================
def create_bar_chart(
    latest_df: pd.DataFrame,
    selected_unit: str,
):
    chart_df = latest_df.sort_values(
        "표시값",
        ascending=True,
    )

    fig = px.bar(
        chart_df,
        x="표시값",
        y="에너지원",
        orientation="h",
        text="표시값",
        color="표시값",
        color_continuous_scale=[
            [0.0, "#3f9146"],
            [0.5, "#a4bd20"],
            [1.0, "#e8c20c"],
        ],
    )

    fig.update_traces(
        texttemplate="%{text:,.1f}",
        textposition="outside",
        cliponaxis=False,
        hovertemplate=(
            "<b>%{y}</b><br>"
            f"배출량: %{{x:,.2f}} {selected_unit}"
            "<extra></extra>"
        ),
    )

    fig.update_layout(
        height=max(
            400,
            72 * len(chart_df),
        ),
        xaxis_title=f"배출량 ({selected_unit})",
        yaxis_title="",
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        margin=dict(
            l=25,
            r=115,
            t=35,
            b=35,
        ),
        font=dict(
            family="Arial, sans-serif",
            color="#2d3730",
        ),
        coloraxis_showscale=False,
    )

    fig.update_xaxes(
        showgrid=True,
        gridcolor="rgba(80,120,70,0.13)",
        zeroline=False,
        tickformat=",",
    )

    fig.update_yaxes(
        showgrid=False,
        automargin=True,
    )

    return fig


# =========================================================
# 상단 대시보드
# =========================================================
st.markdown(
    dedent(
        """
        <div class="hero-card">
            <div class="hero-title">
                🌱 국가 온실가스 배출량 대시보드
            </div>
            <p class="hero-description">
                국가 온실가스 인벤토리 자료를 기반으로 에너지원 및
                배출 분야별 연도 추이를 조회하고 비교할 수 있습니다.
                검색, 다중 선택, 단위 변환 및 데이터 다운로드 기능을 제공합니다.
            </p>
        </div>
        """
    ),
    unsafe_allow_html=True,
)


# =========================================================
# CSV 파일 확인
# =========================================================
CSV_PATH = find_csv_file()

if CSV_PATH is None:
    st.error(
        "데이터 파일을 찾을 수 없습니다."
    )

    st.write(
        "`main.py`와 같은 GitHub 폴더에 다음 CSV 파일을 넣어주세요."
    )

    st.code(
        EXPECTED_FILE_NAME,
        language="text",
    )

    current_files = sorted(
        [
            file.name
            for file in BASE_DIR.iterdir()
            if file.is_file()
        ]
    )

    if current_files:
        st.write(
            "현재 앱 폴더에서 확인된 파일"
        )

        st.code(
            "\n".join(current_files),
            language="text",
        )

    st.stop()


# =========================================================
# 데이터 불러오기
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
        f"데이터를 처리하는 중 오류가 발생했습니다: {error}"
    )
    st.stop()


# =========================================================
# 기본 목록 및 연도 설정
# =========================================================
all_categories = (
    df[category_column]
    .dropna()
    .astype(str)
    .loc[
        lambda values:
        ~values.str.lower().isin(
            [
                "",
                "nan",
                "none",
            ]
        )
    ]
    .drop_duplicates()
    .tolist()
)

year_numbers = sorted(
    int(year)
    for year in year_columns
)

min_year = min(year_numbers)
max_year = max(year_numbers)

preferred_defaults = [
    "총배출량(kt CO2-eq)",
    "순배출량",
    "에너지",
]

default_categories = [
    category
    for category in preferred_defaults
    if category in all_categories
]

if not default_categories:
    default_categories = all_categories[:1]


# =========================================================
# 사이드바
# =========================================================
with st.sidebar:
    st.markdown(
        "## 🌿 데이터 조회"
    )

    st.caption(
        f"사용 파일: {CSV_PATH.name}"
    )

    search_keyword = st.text_input(
        "에너지원·분야 검색",
        placeholder="예: 에너지, 산업, 수송, 폐기물",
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
            "검색 결과가 없어 전체 항목을 표시합니다."
        )
        search_results = all_categories

    available_defaults = [
        category
        for category in default_categories
        if category in search_results
    ]

    selected_categories = st.multiselect(
        "에너지원·배출 분야",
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

    selected_unit = st.radio(
        "배출량 단위",
        options=[
            "kt CO₂-eq",
            "Mt CO₂-eq",
        ],
    )

    show_markers = st.checkbox(
        "그래프에 데이터 점 표시",
        value=True,
    )

    show_labels = st.checkbox(
        "그래프에 수치 표시",
        value=False,
    )

    # -----------------------------------------------------
    # 사이드바 맨 아래 회사 소개
    # -----------------------------------------------------
    st.markdown(
        dedent(
            """
            <div class="sidebar-company-card">
                <div class="sidebar-company-header">
                    <div class="sidebar-company-icon">
                        H↗
                    </div>

                    <div>
                        <div class="sidebar-company-name">
                            hani,inc
                        </div>

                        <div class="sidebar-company-tagline">
                            ENERGY &amp; ENVIRONMENT<br>
                            DATA &amp; ANALYTICS
                        </div>
                    </div>
                </div>

                <div class="sidebar-company-divider"></div>

                <p class="sidebar-company-description">
                    에너지·환경 공공데이터를 직관적으로 시각화하고
                    데이터 기반 의사결정을 지원하는 스마트 분석
                    대시보드를 제공합니다.
                </p>

                <div class="sidebar-company-copy">
                    © 2026 hani,inc
                </div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


# =========================================================
# 선택 항목 확인
# =========================================================
if not selected_categories:
    st.info(
        "왼쪽 메뉴에서 에너지원 또는 배출 분야를 "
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

if selected_unit == "Mt CO₂-eq":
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
# 최신 연도 계산
# =========================================================
latest_year = int(
    filtered_df["연도"].max()
)

latest_values = filtered_df[
    filtered_df["연도"] == latest_year
].copy()


# =========================================================
# 요약 카드
# =========================================================
metric1, metric2, metric3, metric4 = st.columns(4)

metric1.metric(
    "전체 분야",
    f"{len(all_categories):,}개",
)

metric2.metric(
    "선택 분야",
    f"{len(selected_categories):,}개",
)

metric3.metric(
    "조회 기간",
    f"{year_range[0]}–{year_range[1]}",
)

metric4.metric(
    "최근 데이터",
    f"{latest_year}년",
)

st.write("")


# =========================================================
# 탭
# =========================================================
trend_tab, comparison_tab, data_tab = st.tabs(
    [
        "📈 연도별 추이",
        "📊 최근 연도 비교",
        "🗂 데이터 분석",
    ]
)


# =========================================================
# 연도별 추이
# =========================================================
with trend_tab:
    st.subheader(
        "연도별 온실가스 배출량 추이"
    )

    line_fig = create_line_chart(
        chart_df=filtered_df,
        selected_unit=selected_unit,
        show_markers=show_markers,
        show_labels=show_labels,
        start_year=year_range[0],
        end_year=year_range[1],
    )

    st.plotly_chart(
        line_fig,
        use_container_width=True,
        config={
            "displaylogo": False,
            "responsive": True,
            "scrollZoom": False,
        },
    )


# =========================================================
# 최근 연도 비교
# =========================================================
with comparison_tab:
    st.subheader(
        f"{latest_year}년 선택 항목 비교"
    )

    bar_fig = create_bar_chart(
        latest_df=latest_values,
        selected_unit=selected_unit,
    )

    st.plotly_chart(
        bar_fig,
        use_container_width=True,
        config={
            "displaylogo": False,
            "responsive": True,
            "scrollZoom": False,
        },
    )


# =========================================================
# 데이터 분석
# =========================================================
with data_tab:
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

    download_csv = (
        pivot_df
        .to_csv(
            encoding="utf-8-sig"
        )
        .encode("utf-8-sig")
    )

    st.download_button(
        label="선택 데이터 CSV 다운로드",
        data=download_csv,
        file_name="선택_온실가스_배출량.csv",
        mime="text/csv",
    )

    with st.expander(
        "head() 결과 보기"
    ):
        st.dataframe(
            df.head(),
            use_container_width=True,
        )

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

    with st.expander(
        "원본 데이터 전체 보기"
    ):
        st.dataframe(
            df,
            use_container_width=True,
        )
