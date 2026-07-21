from pathlib import Path
import unicodedata

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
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


# 분석에 사용할 최상위 분야
MAJOR_SECTORS = [
    "에너지",
    "산업공정 및 제품사용",
    "농업",
    "LULUCF",
    "폐기물",
]


# 분야별 색상
SECTOR_COLORS = {
    "에너지": "#24753A",
    "산업공정 및 제품사용": "#58A83F",
    "농업": "#94BD2B",
    "LULUCF": "#2E8B77",
    "폐기물": "#E1BE12",
}


# =========================================================
# CSS 디자인
# =========================================================
st.markdown(
    """
<style>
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

/* 상단 대시보드 */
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
    max-width: 1000px;
    margin: 13px 0 0 0;
    color: rgba(255, 255, 255, 0.97);
    font-size: 16px;
    font-weight: 500;
    line-height: 1.75;
}

/* 사이드바 */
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
div[data-testid="stCheckbox"] span,
section[data-testid="stSidebar"]
div[data-testid="stRadio"] span {
    color: #ffffff !important;
}

/* 사이드바 설명 박스 */
.sidebar-info-box {
    margin-top: 18px;
    padding: 13px 14px;
    border-radius: 14px;
    background: rgba(255, 255, 255, 0.15);
    border: 1px solid rgba(255, 255, 255, 0.20);
    color: rgba(255, 255, 255, 0.93);
    font-size: 12px;
    line-height: 1.65;
}

/* 사이드바 회사 카드 */
.sidebar-company-card {
    box-sizing: border-box;
    width: 100%;
    margin-top: 48px;
    margin-bottom: 20px;
    padding: 20px;
    border: 1px solid rgba(255, 255, 255, 0.35);
    border-radius: 22px;
    background: linear-gradient(
        145deg,
        rgba(255, 255, 255, 0.22),
        rgba(255, 255, 255, 0.08)
    );
    box-shadow:
        0 12px 28px rgba(24, 61, 31, 0.20),
        inset 0 1px 0 rgba(255, 255, 255, 0.25);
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
    width: 60px;
    height: 60px;
    flex: 0 0 60px;
    border-radius: 18px;
    background: linear-gradient(
        135deg,
        #ff8a8a 0%,
        #ffc66d 35%,
        #8d70f5 68%,
        #55a7ff 100%
    );
    box-shadow:
        0 8px 20px rgba(54, 48, 135, 0.28),
        inset 0 1px 0 rgba(255, 255, 255, 0.45);
    color: #ffffff !important;
    font-size: 25px;
    font-weight: 900;
}

.sidebar-company-text {
    min-width: 0;
}

.sidebar-company-name {
    margin: 0;
    color: #ffffff !important;
    font-size: 26px;
    font-weight: 900;
    line-height: 1.05;
    letter-spacing: -1px;
}

.sidebar-company-tagline {
    margin-top: 6px;
    color: rgba(255, 255, 255, 0.90) !important;
    font-size: 9px;
    font-weight: 800;
    line-height: 1.45;
    letter-spacing: 0.5px;
}

.sidebar-company-divider {
    width: 100%;
    height: 1px;
    margin: 17px 0 14px 0;
    background: rgba(255, 255, 255, 0.24);
}

.sidebar-company-description {
    margin: 0;
    color: rgba(255, 255, 255, 0.94) !important;
    font-size: 13px;
    line-height: 1.7;
    word-break: keep-all;
}

.sidebar-company-copy {
    margin-top: 13px;
    color: rgba(255, 255, 255, 0.65) !important;
    font-size: 10px;
}

/* 메트릭 카드 */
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

/* 안내 카드 */
.notice-card {
    margin: 18px 0 22px 0;
    padding: 16px 18px;
    border-left: 5px solid #77b82a;
    border-radius: 12px;
    background: #f6fbf2;
    color: #405147;
    font-size: 14px;
    line-height: 1.7;
}

/* 본문 */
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

/* 탭 */
div[data-baseweb="tab-list"] {
    gap: 14px;
    border-bottom: 1px solid #e5e9e3;
}

button[data-baseweb="tab"] {
    color: #59605b;
    font-weight: 750;
}

button[data-baseweb="tab"][aria-selected="true"] {
    color: #24743a;
    border-bottom-color: #ef4b55;
}

/* 표 */
div[data-testid="stDataFrame"] {
    border: 1px solid #e3e8e1;
    border-radius: 14px;
    overflow: hidden;
}

/* 다운로드 버튼 */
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
}

div.stDownloadButton > button:hover {
    border: none;
    color: #ffffff;
}

/* 모바일 */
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
""",
    unsafe_allow_html=True,
)


# =========================================================
# 보조 함수
# =========================================================
def normalize_text(text: str) -> str:
    """한글 파일명의 유니코드 차이를 보정합니다."""
    return unicodedata.normalize(
        "NFC",
        str(text),
    ).strip()


def find_csv_file():
    """
    main.py와 같은 폴더에서 CSV 파일을 찾습니다.
    """
    exact_path = BASE_DIR / EXPECTED_FILE_NAME

    if exact_path.exists():
        return exact_path

    csv_files = sorted(BASE_DIR.glob("*.csv"))

    expected_normalized = normalize_text(
        EXPECTED_FILE_NAME
    )

    for csv_file in csv_files:
        if normalize_text(csv_file.name) == expected_normalized:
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


@st.cache_data
def load_data(file_path: str) -> pd.DataFrame:
    """
    여러 인코딩을 순서대로 시도하여 CSV를 읽습니다.
    """
    encodings = [
        "utf-8-sig",
        "utf-8",
        "cp949",
        "euc-kr",
    ]

    for encoding in encodings:
        try:
            return pd.read_csv(
                file_path,
                encoding=encoding,
            )

        except UnicodeDecodeError:
            continue

    raise ValueError(
        "CSV 파일의 인코딩을 확인할 수 없습니다."
    )


def prepare_data(raw_df: pd.DataFrame):
    """
    원본 데이터를 숫자로 변환하고 긴 형식으로 정리합니다.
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
            "연도 형식의 열을 찾지 못했습니다."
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
            category_column: "항목"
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

    long_df["연도"] = long_df["연도"].astype(int)

    return (
        df,
        long_df,
        year_columns,
        category_column,
    )


def get_major_sector_data(long_df: pd.DataFrame):
    """
    A, B, C, D 등의 하위 항목을 제외하고
    최상위 5개 분야만 추출합니다.
    """
    sector_df = long_df[
        long_df["항목"].isin(MAJOR_SECTORS)
    ].copy()

    sector_df = sector_df.rename(
        columns={
            "항목": "분야"
        }
    )

    return sector_df


def get_total_emissions_data(long_df: pd.DataFrame):
    """
    총배출량 행을 추출합니다.
    """
    total_candidates = long_df[
        long_df["항목"]
        .astype(str)
        .str.startswith("총배출량")
    ].copy()

    if total_candidates.empty:
        raise ValueError(
            "총배출량 항목을 찾을 수 없습니다."
        )

    total_df = (
        total_candidates[
            ["연도", "배출량"]
        ]
        .drop_duplicates(
            subset=["연도"]
        )
        .rename(
            columns={
                "배출량": "총배출량"
            }
        )
    )

    return total_df


def create_sector_line_chart(
    chart_df: pd.DataFrame,
    selected_unit: str,
    show_markers: bool,
    show_labels: bool,
    start_year: int,
    end_year: int,
):
    """
    최상위 분야별 연도 추이 꺾은선 그래프
    """
    fig = px.line(
        chart_df,
        x="연도",
        y="표시값",
        color="분야",
        markers=show_markers,
        text=(
            "표시값"
            if show_labels
            else None
        ),
        color_discrete_map=SECTOR_COLORS,
        category_orders={
            "분야": MAJOR_SECTORS
        },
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
        legend_title_text="배출 분야",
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
        tickformat=",",
        zeroline=True,
        zerolinecolor="rgba(60,70,60,0.35)",
    )

    return fig


def create_sector_bar_chart(
    latest_df: pd.DataFrame,
    selected_unit: str,
):
    """
    선택 연도의 분야별 배출량과 총배출량 대비 비율을
    가로 막대그래프로 표시합니다.
    """
    chart_df = latest_df.copy()

    chart_df["표시문구"] = chart_df.apply(
        lambda row: (
            f"{row['표시값']:,.1f} "
            f"{selected_unit} "
            f"({row['비율']:+.1f}%)"
        ),
        axis=1,
    )

    # 양수 분야는 큰 값부터 위에 표시하고
    # 음수인 LULUCF는 아래쪽에 표시
    chart_df = chart_df.sort_values(
        "표시값",
        ascending=True,
    )

    bar_colors = [
        SECTOR_COLORS.get(
            sector,
            "#5FA645",
        )
        for sector in chart_df["분야"]
    ]

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            x=chart_df["표시값"],
            y=chart_df["분야"],
            orientation="h",
            marker=dict(
                color=bar_colors,
            ),
            text=chart_df["표시문구"],
            textposition="outside",
            cliponaxis=False,
            customdata=chart_df[
                [
                    "배출량",
                    "총배출량",
                    "비율",
                ]
            ],
            hovertemplate=(
                "<b>%{y}</b><br>"
                f"배출량: %{{x:,.2f}} {selected_unit}<br>"
                "총배출량 대비: %{customdata[2]:.2f}%"
                "<extra></extra>"
            ),
        )
    )

    maximum_value = chart_df["표시값"].max()
    minimum_value = chart_df["표시값"].min()

    right_margin = max(
        abs(maximum_value) * 0.32,
        1,
    )

    left_margin = max(
        abs(minimum_value) * 0.22,
        1,
    )

    fig.update_layout(
        height=max(
            480,
            82 * len(chart_df),
        ),
        xaxis_title=f"배출량 ({selected_unit})",
        yaxis_title="",
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        margin=dict(
            l=25,
            r=180,
            t=45,
            b=45,
        ),
        font=dict(
            family="Arial, sans-serif",
            color="#2d3730",
        ),
        showlegend=False,
    )

    fig.update_xaxes(
        range=[
            min(0, minimum_value - left_margin),
            maximum_value + right_margin,
        ],
        showgrid=True,
        gridcolor="rgba(80,120,70,0.13)",
        zeroline=True,
        zerolinecolor="rgba(40,60,45,0.45)",
        tickformat=",",
    )

    fig.update_yaxes(
        showgrid=False,
        automargin=True,
    )

    return fig


def create_percentage_bar_chart(
    latest_df: pd.DataFrame,
):
    """
    총배출량 대비 분야별 비율만 표시하는 그래프입니다.
    """
    chart_df = latest_df.copy()

    chart_df["비율표시"] = chart_df["비율"].map(
        lambda value: f"{value:+.1f}%"
    )

    chart_df = chart_df.sort_values(
        "비율",
        ascending=True,
    )

    bar_colors = [
        SECTOR_COLORS.get(
            sector,
            "#5FA645",
        )
        for sector in chart_df["분야"]
    ]

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            x=chart_df["비율"],
            y=chart_df["분야"],
            orientation="h",
            marker=dict(
                color=bar_colors,
            ),
            text=chart_df["비율표시"],
            textposition="outside",
            cliponaxis=False,
            customdata=chart_df[
                [
                    "배출량",
                    "총배출량",
                ]
            ],
            hovertemplate=(
                "<b>%{y}</b><br>"
                "총배출량 대비 비율: %{x:.2f}%<br>"
                "원자료 배출량: %{customdata[0]:,.2f} kt CO₂-eq"
                "<extra></extra>"
            ),
        )
    )

    max_ratio = chart_df["비율"].max()
    min_ratio = chart_df["비율"].min()

    fig.update_layout(
        height=max(
            440,
            75 * len(chart_df),
        ),
        xaxis_title="총배출량 대비 비율 (%)",
        yaxis_title="",
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        margin=dict(
            l=25,
            r=100,
            t=35,
            b=45,
        ),
        font=dict(
            family="Arial, sans-serif",
            color="#2d3730",
        ),
        showlegend=False,
    )

    fig.update_xaxes(
        range=[
            min(-5, min_ratio * 1.25),
            max_ratio * 1.20,
        ],
        showgrid=True,
        gridcolor="rgba(80,120,70,0.13)",
        zeroline=True,
        zerolinecolor="rgba(40,60,45,0.45)",
        ticksuffix="%",
    )

    fig.update_yaxes(
        showgrid=False,
        automargin=True,
    )

    return fig


# =========================================================
# 상단 대시보드
# =========================================================
hero_html = """
<div class="hero-card">
  <div class="hero-title">🌱 국가 온실가스 배출량 대시보드</div>
  <div class="hero-description">
    국가 온실가스 인벤토리의 세부 A·B·C·D 항목을 최상위 분야로
    통합하여 에너지, 산업공정 및 제품사용, 농업, LULUCF, 폐기물의
    연도별 배출량과 총배출량 대비 비율을 비교합니다.
  </div>
</div>
"""

st.markdown(
    hero_html,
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
        "`main.py`와 같은 폴더에 다음 CSV 파일을 넣어주세요."
    )

    st.code(
        EXPECTED_FILE_NAME,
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

    sector_df = get_major_sector_data(
        long_df
    )

    total_df = get_total_emissions_data(
        long_df
    )

except Exception as error:
    st.error(
        f"데이터 처리 중 오류가 발생했습니다: {error}"
    )
    st.stop()


# =========================================================
# 데이터 검증
# =========================================================
available_sectors = [
    sector
    for sector in MAJOR_SECTORS
    if sector in sector_df["분야"].unique()
]

missing_sectors = [
    sector
    for sector in MAJOR_SECTORS
    if sector not in available_sectors
]

if not available_sectors:
    st.error(
        "최상위 배출 분야를 데이터에서 찾지 못했습니다."
    )
    st.stop()


year_numbers = sorted(
    int(year)
    for year in year_columns
)

min_year = min(year_numbers)
max_year = max(year_numbers)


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

    selected_sectors = st.multiselect(
        "통합 배출 분야",
        options=available_sectors,
        default=available_sectors,
        help=(
            "원본의 A, B, C, D 등 세부 항목은 제외하고 "
            "최상위 분야만 표시합니다."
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

    comparison_year = st.slider(
        "분야 비교 기준 연도",
        min_value=year_range[0],
        max_value=year_range[1],
        value=year_range[1],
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
        "꺾은선에 데이터 점 표시",
        value=True,
    )

    show_labels = st.checkbox(
        "꺾은선에 수치 표시",
        value=False,
    )

    st.markdown(
        """
<div class="sidebar-info-box">
원본 데이터의 A·B·C·D 등은 각 분야의 세부 항목입니다.
이 대시보드는 중복 합산을 방지하기 위해 이미 집계된 최상위
분야 행만 사용합니다.
</div>
""",
        unsafe_allow_html=True,
    )

    if missing_sectors:
        st.warning(
            "데이터에서 찾지 못한 분야: "
            + ", ".join(missing_sectors)
        )

    company_card_html = """
<div class="sidebar-company-card">
  <div class="sidebar-company-header">
    <div class="sidebar-company-icon">H↗</div>
    <div class="sidebar-company-text">
      <div class="sidebar-company-name">hani,inc</div>
      <div class="sidebar-company-tagline">
        ENERGY &amp; ENVIRONMENT<br>
        DATA &amp; ANALYTICS
      </div>
    </div>
  </div>
  <div class="sidebar-company-divider"></div>
  <div class="sidebar-company-description">
    에너지·환경 공공데이터를 직관적으로 시각화하고
    데이터 기반 의사결정을 지원하는 스마트 분석
    대시보드를 제공합니다.
  </div>
  <div class="sidebar-company-copy">
    © 2026 hani,inc
  </div>
</div>
"""

    st.markdown(
        company_card_html,
        unsafe_allow_html=True,
    )


# =========================================================
# 선택 항목 확인
# =========================================================
if not selected_sectors:
    st.info(
        "왼쪽 메뉴에서 배출 분야를 하나 이상 선택해주세요."
    )
    st.stop()


# =========================================================
# 연도 및 분야 필터링
# =========================================================
filtered_sector_df = sector_df[
    sector_df["분야"].isin(
        selected_sectors
    )
    & sector_df["연도"].between(
        year_range[0],
        year_range[1],
    )
].copy()


if selected_unit == "Mt CO₂-eq":
    filtered_sector_df["표시값"] = (
        filtered_sector_df["배출량"] / 1000
    )
else:
    filtered_sector_df["표시값"] = (
        filtered_sector_df["배출량"]
    )


filtered_sector_df = filtered_sector_df.dropna(
    subset=["표시값"]
)


if filtered_sector_df.empty:
    st.warning(
        "선택한 조건에 표시할 데이터가 없습니다."
    )
    st.stop()


# =========================================================
# 비교 연도 데이터 및 비율 계산
# =========================================================
comparison_df = sector_df[
    sector_df["분야"].isin(
        selected_sectors
    )
    & (
        sector_df["연도"]
        == comparison_year
    )
].copy()


comparison_df = comparison_df.merge(
    total_df,
    on="연도",
    how="left",
)


comparison_df["비율"] = (
    comparison_df["배출량"]
    / comparison_df["총배출량"]
    * 100
)


if selected_unit == "Mt CO₂-eq":
    comparison_df["표시값"] = (
        comparison_df["배출량"] / 1000
    )
else:
    comparison_df["표시값"] = (
        comparison_df["배출량"]
    )


comparison_df = comparison_df.dropna(
    subset=[
        "표시값",
        "총배출량",
        "비율",
    ]
)


if comparison_df.empty:
    st.warning(
        f"{comparison_year}년에 비교할 데이터가 없습니다."
    )
    st.stop()


# =========================================================
# 비교 연도 총배출량
# =========================================================
comparison_total_row = total_df[
    total_df["연도"] == comparison_year
]

if comparison_total_row.empty:
    comparison_total = float("nan")
else:
    comparison_total = float(
        comparison_total_row.iloc[0]["총배출량"]
    )


comparison_net_candidates = long_df[
    (
        long_df["항목"] == "순배출량"
    )
    & (
        long_df["연도"] == comparison_year
    )
]

if comparison_net_candidates.empty:
    comparison_net = float("nan")
else:
    comparison_net = float(
        comparison_net_candidates.iloc[0]["배출량"]
    )


if selected_unit == "Mt CO₂-eq":
    metric_total = comparison_total / 1000
    metric_net = comparison_net / 1000
else:
    metric_total = comparison_total
    metric_net = comparison_net


# =========================================================
# 요약 카드
# =========================================================
metric1, metric2, metric3, metric4 = st.columns(4)

metric1.metric(
    "통합 분야",
    f"{len(available_sectors)}개",
)

metric2.metric(
    "선택 분야",
    f"{len(selected_sectors)}개",
)

metric3.metric(
    f"{comparison_year}년 총배출량",
    (
        f"{metric_total:,.1f} {selected_unit}"
        if pd.notna(metric_total)
        else "-"
    ),
)

metric4.metric(
    f"{comparison_year}년 순배출량",
    (
        f"{metric_net:,.1f} {selected_unit}"
        if pd.notna(metric_net)
        else "-"
    ),
)


st.markdown(
    """
<div class="notice-card">
<b>비율 계산 기준:</b> 각 분야의 배출량을 해당 연도의
원자료 총배출량으로 나누어 계산했습니다.
LULUCF가 온실가스를 흡수한 경우 배출량과 비율이 음수로 표시됩니다.
</div>
""",
    unsafe_allow_html=True,
)


# =========================================================
# 탭 구성
# =========================================================
trend_tab, sector_tab, percentage_tab, data_tab = st.tabs(
    [
        "📈 분야별 연도 추이",
        "📊 분야별 배출량",
        "💯 분야별 비율",
        "🗂 데이터 분석",
    ]
)


# =========================================================
# 분야별 연도 추이
# =========================================================
with trend_tab:
    st.subheader(
        "통합 분야별 온실가스 배출량 추이"
    )

    line_fig = create_sector_line_chart(
        chart_df=filtered_sector_df,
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
# 분야별 배출량 막대그래프
# =========================================================
with sector_tab:
    st.subheader(
        f"{comparison_year}년 분야별 배출량 및 비율"
    )

    st.caption(
        "막대 끝에 배출량과 총배출량 대비 비율이 함께 표시됩니다."
    )

    sector_bar_fig = create_sector_bar_chart(
        latest_df=comparison_df,
        selected_unit=selected_unit,
    )

    st.plotly_chart(
        sector_bar_fig,
        use_container_width=True,
        config={
            "displaylogo": False,
            "responsive": True,
            "scrollZoom": False,
        },
    )


# =========================================================
# 분야별 비율 막대그래프
# =========================================================
with percentage_tab:
    st.subheader(
        f"{comparison_year}년 총배출량 대비 분야별 비율"
    )

    percentage_fig = create_percentage_bar_chart(
        latest_df=comparison_df,
    )

    st.plotly_chart(
        percentage_fig,
        use_container_width=True,
        config={
            "displaylogo": False,
            "responsive": True,
            "scrollZoom": False,
        },
    )

    percentage_table = comparison_df[
        [
            "분야",
            "배출량",
            "총배출량",
            "비율",
        ]
    ].copy()

    percentage_table = percentage_table.sort_values(
        "비율",
        ascending=False,
    )

    percentage_table = percentage_table.rename(
        columns={
            "배출량": "배출량 (kt CO₂-eq)",
            "총배출량": "총배출량 (kt CO₂-eq)",
            "비율": "총배출량 대비 비율 (%)",
        }
    )

    st.dataframe(
        percentage_table.style.format(
            {
                "배출량 (kt CO₂-eq)": "{:,.2f}",
                "총배출량 (kt CO₂-eq)": "{:,.2f}",
                "총배출량 대비 비율 (%)": "{:+.2f}%",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )


# =========================================================
# 데이터 분석
# =========================================================
with data_tab:
    st.subheader(
        "통합 분야별 연도 데이터"
    )

    pivot_df = filtered_sector_df.pivot_table(
        index="연도",
        columns="분야",
        values="표시값",
        aggfunc="first",
    ).sort_index()

    ordered_columns = [
        sector
        for sector in MAJOR_SECTORS
        if sector in pivot_df.columns
    ]

    pivot_df = pivot_df[
        ordered_columns
    ]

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
        label="통합 분야 데이터 CSV 다운로드",
        data=download_csv,
        file_name="통합_분야별_온실가스_배출량.csv",
        mime="text/csv",
    )

    with st.expander(
        "비교 연도 상세 데이터 보기"
    ):
        detail_df = comparison_df[
            [
                "연도",
                "분야",
                "배출량",
                "총배출량",
                "비율",
            ]
        ].copy()

        detail_df = detail_df.rename(
            columns={
                "배출량": "배출량 (kt CO₂-eq)",
                "총배출량": "총배출량 (kt CO₂-eq)",
                "비율": "비율 (%)",
            }
        )

        st.dataframe(
            detail_df.style.format(
                {
                    "배출량 (kt CO₂-eq)": "{:,.2f}",
                    "총배출량 (kt CO₂-eq)": "{:,.2f}",
                    "비율 (%)": "{:+.2f}%",
                }
            ),
            use_container_width=True,
            hide_index=True,
        )

    with st.expander(
        "원본 데이터 head() 보기"
    ):
        st.dataframe(
            df.head(),
            use_container_width=True,
        )

    with st.expander(
        "원본 데이터 describe() 보기"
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
