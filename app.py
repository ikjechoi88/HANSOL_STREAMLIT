import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
from openai import OpenAI
import pypdf
import io
import smtplib
import textwrap
import requests
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

st.set_page_config(
    page_title="국내 주식 대시보드",
    page_icon="📈",
    layout="wide",
)

# ── 글로벌 CSS ────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

/* ── 전체 배경 */
.stApp {
    background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
    font-family: 'Inter', sans-serif;
}

/* ── 메인 컨테이너 */
.block-container {
    padding: 2rem 3rem !important;
    max-width: 1400px;
}

/* ── 사이드바 */
[data-testid="stSidebar"] {
    background: rgba(255,255,255,0.04) !important;
    backdrop-filter: blur(20px);
    border-right: 1px solid rgba(255,255,255,0.08);
}
[data-testid="stSidebar"] * { color: #e2e8f0 !important; }
[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stTextInput label,
[data-testid="stSidebar"] .stMultiSelect label { color: #94a3b8 !important; font-size: 12px !important; }

/* ── 타이틀 */
h1 {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    font-size: 2.8rem !important;
    font-weight: 700 !important;
    letter-spacing: -0.5px;
    margin-bottom: 0 !important;
}
h2 { color: #e2e8f0 !important; font-weight: 600 !important; font-size: 1.4rem !important; }
h3 { color: #cbd5e1 !important; font-weight: 500 !important; }
h4 { color: #94a3b8 !important; font-weight: 500 !important; font-size: 0.95rem !important; }
p, span, div, label { color: #cbd5e1; }

/* ── caption */
.stCaption, [data-testid="stCaptionContainer"] p { color: #64748b !important; font-size: 12px !important; }

/* ── 카드형 컨테이너 */
[data-testid="stVerticalBlock"] > [data-testid="element-container"] > div[data-testid="stVerticalBlock"] {
    background: rgba(255,255,255,0.05);
    border-radius: 16px;
    border: 1px solid rgba(255,255,255,0.08);
}

/* ── 탭 */
.stTabs [data-baseweb="tab-list"] {
    background: rgba(255,255,255,0.04);
    border-radius: 12px;
    padding: 4px;
    gap: 2px;
    border: 1px solid rgba(255,255,255,0.08);
}
.stTabs [data-baseweb="tab"] {
    background: transparent !important;
    color: #94a3b8 !important;
    border-radius: 10px !important;
    padding: 8px 18px !important;
    font-weight: 500 !important;
    font-size: 13px !important;
    transition: all 0.2s ease;
    border: none !important;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #667eea, #764ba2) !important;
    color: #fff !important;
    box-shadow: 0 4px 15px rgba(102,126,234,0.4) !important;
}
.stTabs [data-baseweb="tab-panel"] {
    padding-top: 1.5rem !important;
}

/* ── 버튼 */
.stButton > button {
    background: linear-gradient(135deg, #667eea, #764ba2) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 10px 20px !important;
    font-weight: 600 !important;
    font-size: 13px !important;
    letter-spacing: 0.3px;
    transition: all 0.25s ease !important;
    box-shadow: 0 4px 15px rgba(102,126,234,0.3) !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 25px rgba(102,126,234,0.5) !important;
}
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #f093fb, #f5576c) !important;
    box-shadow: 0 4px 15px rgba(240,147,251,0.35) !important;
}
.stButton > button[kind="primary"]:hover {
    box-shadow: 0 8px 25px rgba(240,147,251,0.55) !important;
}

/* ── 입력 필드 */
.stTextInput input, .stNumberInput input {
    background: rgba(255,255,255,0.06) !important;
    border: 1px solid rgba(255,255,255,0.12) !important;
    border-radius: 10px !important;
    color: #e2e8f0 !important;
    font-size: 13px !important;
    transition: border 0.2s;
}
.stTextInput input:focus, .stNumberInput input:focus {
    border-color: #667eea !important;
    box-shadow: 0 0 0 3px rgba(102,126,234,0.2) !important;
}

/* ── 셀렉트박스 */
.stSelectbox > div > div {
    background: rgba(255,255,255,0.06) !important;
    border: 1px solid rgba(255,255,255,0.12) !important;
    border-radius: 10px !important;
    color: #e2e8f0 !important;
}

/* ── 멀티셀렉트 */
.stMultiSelect > div > div {
    background: rgba(255,255,255,0.06) !important;
    border: 1px solid rgba(255,255,255,0.12) !important;
    border-radius: 10px !important;
}
.stMultiSelect span[data-baseweb="tag"] {
    background: linear-gradient(135deg, #667eea, #764ba2) !important;
    border-radius: 6px !important;
}

/* ── 슬라이더 */
.stSlider [data-baseweb="slider"] div[role="slider"] {
    background: linear-gradient(135deg, #667eea, #764ba2) !important;
    box-shadow: 0 2px 8px rgba(102,126,234,0.5) !important;
}
.stSlider [data-baseweb="slider"] div[data-testid="stThumbValue"] { color: #667eea !important; }

/* ── 데이터프레임 */
[data-testid="stDataFrame"] {
    border-radius: 14px !important;
    overflow: hidden;
    border: 1px solid rgba(255,255,255,0.08) !important;
    box-shadow: 0 8px 32px rgba(0,0,0,0.3);
}
[data-testid="stDataFrame"] thead tr th {
    background: linear-gradient(135deg, #667eea, #764ba2) !important;
    color: #fff !important;
    font-weight: 600 !important;
    font-size: 12px !important;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}
[data-testid="stDataFrame"] tbody tr { background: rgba(255,255,255,0.02) !important; }
[data-testid="stDataFrame"] tbody tr:hover { background: rgba(102,126,234,0.1) !important; }

/* ── expander */
.streamlit-expanderHeader {
    background: rgba(255,255,255,0.05) !important;
    border-radius: 12px !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    color: #e2e8f0 !important;
    font-weight: 500 !important;
    padding: 12px 16px !important;
}
.streamlit-expanderContent {
    background: rgba(255,255,255,0.03) !important;
    border: 1px solid rgba(255,255,255,0.06) !important;
    border-top: none !important;
    border-radius: 0 0 12px 12px !important;
}

/* ── container(border=True) */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 14px !important;
    padding: 16px !important;
    box-shadow: 0 4px 24px rgba(0,0,0,0.2);
    transition: box-shadow 0.2s, border-color 0.2s;
}
[data-testid="stVerticalBlockBorderWrapper"]:hover {
    border-color: rgba(102,126,234,0.4) !important;
    box-shadow: 0 8px 32px rgba(102,126,234,0.15);
}

/* ── 알림 박스 */
.stAlert { border-radius: 12px !important; border: none !important; backdrop-filter: blur(10px); }
[data-testid="stNotification"] { border-radius: 12px !important; }

/* ── success / info / warning / error */
div[data-testid="stNotification"][data-type="success"] { background: rgba(16,185,129,0.15) !important; border-left: 3px solid #10b981 !important; }
div[data-testid="stNotification"][data-type="info"]    { background: rgba(102,126,234,0.15) !important; border-left: 3px solid #667eea !important; }
div[data-testid="stNotification"][data-type="warning"] { background: rgba(245,158,11,0.15) !important; border-left: 3px solid #f59e0b !important; }
div[data-testid="stNotification"][data-type="error"]   { background: rgba(239,68,68,0.15) !important; border-left: 3px solid #ef4444 !important; }

/* ── chat */
[data-testid="stChatMessage"] {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: 14px !important;
    margin-bottom: 10px !important;
}
[data-testid="stChatInput"] > div {
    background: rgba(255,255,255,0.06) !important;
    border: 1px solid rgba(255,255,255,0.12) !important;
    border-radius: 14px !important;
}

/* ── checkbox */
.stCheckbox label { color: #cbd5e1 !important; font-size: 13px !important; }

/* ── divider */
hr { border-color: rgba(255,255,255,0.08) !important; margin: 1.5rem 0 !important; }

/* ── spinner */
.stSpinner > div { border-top-color: #667eea !important; }

/* ── plotly 배경 투명 처리 */
.js-plotly-plot .plotly { background: transparent !important; }

/* ── 메트릭 카드 (커스텀) */
.metric-card {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 16px;
    padding: 20px 24px;
    text-align: center;
    transition: all 0.25s ease;
    box-shadow: 0 4px 20px rgba(0,0,0,0.2);
}
.metric-card:hover {
    border-color: rgba(102,126,234,0.5);
    box-shadow: 0 8px 30px rgba(102,126,234,0.2);
    transform: translateY(-2px);
}
.metric-name  { font-size: 12px; color: #64748b; font-weight: 600; text-transform: uppercase; letter-spacing: 0.8px; margin-bottom: 8px; }
.metric-price { font-size: 22px; color: #f1f5f9; font-weight: 700; letter-spacing: -0.5px; }
.metric-up    { font-size: 13px; color: #34d399; font-weight: 600; margin-top: 4px; }
.metric-down  { font-size: 13px; color: #f87171; font-weight: 600; margin-top: 4px; }
.metric-flat  { font-size: 13px; color: #94a3b8; font-weight: 600; margin-top: 4px; }

/* ── 섹션 헤더 */
.section-header {
    display: flex; align-items: center; gap: 10px;
    margin-bottom: 1.2rem;
    padding-bottom: 10px;
    border-bottom: 1px solid rgba(255,255,255,0.08);
}
.section-header span { font-size: 1.2rem; font-weight: 600; color: #e2e8f0; }

/* ── 뱃지 */
.badge {
    display: inline-block;
    padding: 2px 10px;
    border-radius: 999px;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.3px;
}
.badge-purple { background: rgba(102,126,234,0.2); color: #a5b4fc; border: 1px solid rgba(102,126,234,0.3); }
.badge-green  { background: rgba(52,211,153,0.15); color: #6ee7b7; border: 1px solid rgba(52,211,153,0.25); }
.badge-red    { background: rgba(248,113,113,0.15); color: #fca5a5; border: 1px solid rgba(248,113,113,0.25); }
</style>
""", unsafe_allow_html=True)

# ── 상수 ──────────────────────────────────────────────────
STOCKS = {
    "삼성전자":        "005930.KS",
    "SK하이닉스":      "000660.KS",
    "LG에너지솔루션":  "373220.KS",
    "삼성바이오로직스": "207940.KS",
    "현대차":          "005380.KS",
    "POSCO홀딩스":     "005490.KS",
    "카카오":          "035720.KS",
    "NAVER":           "035420.KS",
    "셀트리온":        "068270.KS",
    "기아":            "000270.KS",
}

CORPCODE_PATH = "corpcode.csv"

DART_BASE = "https://opendart.fss.or.kr/api"

STOCK_TO_DART = {
    "삼성전자":        "삼성전자",
    "SK하이닉스":      "SK하이닉스",
    "LG에너지솔루션":  "LG에너지솔루션",
    "삼성바이오로직스": "삼성바이오로직스",
    "현대차":          "현대자동차",
    "POSCO홀딩스":     "POSCO홀딩스",
    "카카오":          "카카오",
    "NAVER":           "NAVER",
    "셀트리온":        "셀트리온",
    "기아":            "기아",
}

PBLNTF_OPTIONS = {
    "전체":         "A",
    "주요사항보고":  "B",
    "발행공시":      "C",
    "지분공시":      "D",
    "기타공시":      "E",
    "외부감사관련":  "F",
    "펀드공시":      "G",
    "자산유동화":    "H",
    "거래소공시":    "I",
    "공정위공시":    "J",
}

# ── 캐시 함수 (앱 시작 시 1회만 실행) ───────────────────────

@st.cache_data(ttl=300)
def load_data(ticker_items: tuple, period: str) -> dict:
    """주가 데이터를 병렬로 수집한다."""
    def _fetch(name, ticker):
        df = yf.download(ticker, period=period, auto_adjust=True, progress=False)
        return name, df if not df.empty else None

    frames = {}
    with ThreadPoolExecutor(max_workers=10) as ex:
        futures = {ex.submit(_fetch, n, t): n for n, t in ticker_items}
        for f in as_completed(futures):
            name, df = f.result()
            if df is not None:
                frames[name] = df
    # 원래 순서 유지
    return {n: frames[n] for n, _ in ticker_items if n in frames}


@st.cache_data(ttl=600)
def load_news(ticker_items: tuple, max_per_stock: int = 5) -> dict:
    """뉴스를 병렬로 수집한다."""
    def _parse_article(a: dict) -> dict:
        content  = a.get("content", {})
        title    = content.get("title", a.get("title", "제목 없음"))
        summary  = content.get("summary", "")
        pub_raw  = content.get("pubDate", "")
        provider = content.get("provider", {})
        source   = provider.get("displayName", "") if isinstance(provider, dict) else ""
        links    = content.get("canonicalUrl", {})
        url      = links.get("url", "") if isinstance(links, dict) else ""
        try:
            pub_str = datetime.strptime(pub_raw, "%Y-%m-%dT%H:%M:%SZ").strftime("%Y-%m-%d %H:%M")
        except Exception:
            pub_str = pub_raw[:10] if pub_raw else ""
        return {"title": title, "summary": summary, "source": source, "date": pub_str, "url": url}

    def _fetch(name, ticker):
        try:
            articles = yf.Ticker(ticker).news or []
            return name, [_parse_article(a) for a in articles[:max_per_stock]]
        except Exception:
            return name, []

    news_map = {}
    with ThreadPoolExecutor(max_workers=10) as ex:
        futures = {ex.submit(_fetch, n, t): n for n, t in ticker_items}
        for f in as_completed(futures):
            name, articles = f.result()
            news_map[name] = articles
    return {n: news_map.get(n, []) for n, _ in ticker_items}


@st.cache_data
def load_corpcode(path: str) -> dict:
    """corpcode.csv를 dict로 인덱싱해 O(1) 조회를 가능하게 한다."""
    df = pd.read_csv(path, dtype=str).fillna("")
    df.columns = df.columns.str.strip()
    # corp_name → corp_code 매핑
    return dict(zip(df["corp_name"], df["corp_code"]))


@st.cache_data(ttl=600)
def fetch_disclosures(api_key: str, corp_code: str,
                      bgn_de: str, end_de: str,
                      pblntf_ty: str, page_count: int) -> dict:
    r = requests.get(
        f"{DART_BASE}/list.json",
        params={"crtfc_key": api_key, "corp_code": corp_code,
                "bgn_de": bgn_de, "end_de": end_de,
                "pblntf_ty": pblntf_ty, "page_count": page_count},
        timeout=10,
    )
    r.raise_for_status()
    return r.json()


@st.cache_data(ttl=600)
def fetch_company_info(api_key: str, corp_code: str) -> dict:
    r = requests.get(
        f"{DART_BASE}/company.json",
        params={"crtfc_key": api_key, "corp_code": corp_code},
        timeout=10,
    )
    r.raise_for_status()
    return r.json()


# ── 헬퍼 함수 (캐시 불필요 — 순수 계산) ─────────────────────

def get_summary(name: str, df: pd.DataFrame) -> dict:
    close   = df["Close"].squeeze()
    latest  = float(close.iloc[-1])
    prev    = float(close.iloc[-2]) if len(close) > 1 else latest
    chg     = latest - prev
    chg_pct = chg / prev * 100
    return {
        "종목":       name,
        "현재가":     f"{latest:,.0f}",
        "전일대비":   f"{chg:+,.0f}",
        "등락률":     f"{chg_pct:+.2f}%",
        "고가(기간)": f"{float(close.max()):,.0f}",
        "저가(기간)": f"{float(close.min()):,.0f}",
        "_chg_pct":   chg_pct,
    }


def color_change(val: str) -> str:
    if isinstance(val, str) and val.startswith("+"):
        return "color: #e74c3c; font-weight:bold"
    if isinstance(val, str) and val.startswith("-"):
        return "color: #2980b9; font-weight:bold"
    return ""


def build_stock_context(summaries: list, period_label: str) -> str:
    lines = [f"[주식 데이터] 조회 기간: {period_label}"]
    for s in summaries:
        lines.append(
            f"- {s['종목']}: 현재가 {s['현재가']}원, 전일대비 {s['전일대비']}원 ({s['등락률']}), "
            f"기간 고가 {s['고가(기간)']}원, 기간 저가 {s['저가(기간)']}원"
        )
    return "\n".join(lines)


def build_news_context(news_map: dict) -> str:
    lines = ["\n[최신 뉴스]"]
    has_news = False
    for sname, articles in news_map.items():
        if not articles:
            continue
        has_news = True
        lines.append(f"\n▶ {sname}")
        for a in articles:
            lines.append(f"  - [{a['date']}] {a['title']}")
            if a["summary"]:
                lines.append(f"    요약: {a['summary'][:200]}")
    return "\n".join(lines) if has_news else ""


def extract_pdf_text(uploaded_file) -> str:
    reader = pypdf.PdfReader(io.BytesIO(uploaded_file.read()))
    return "\n".join(p.extract_text() or "" for p in reader.pages)


def find_corp_code(dart_name: str, code_index: dict) -> str:
    """dict 인덱스에서 O(1) 조회, 없으면 부분 일치 시도."""
    if dart_name in code_index:
        return code_index[dart_name]
    for name, code in code_index.items():
        if dart_name in name:
            return code
    return ""


def generate_ai_summary(summaries, news_map, period_label, api_key) -> str:
    stock_lines = [f"조회 기간: {period_label}"]
    for s in summaries:
        stock_lines.append(
            f"- {s['종목']}: 현재가 {s['현재가']}원, 등락률 {s['등락률']}, "
            f"고가 {s['고가(기간)']}원, 저가 {s['저가(기간)']}원"
        )
    news_lines = [f"[{sn}] {a['title']}" for sn, arts in news_map.items() for a in arts]
    prompt = (
        "아래 주식 데이터와 최신 뉴스를 바탕으로 국내 주식 시장 전반의 동향과 "
        "주요 이슈를 3~5문단으로 종합 분석해주세요. 투자 권유는 하지 마세요.\n\n"
        + "\n".join(stock_lines)
        + ("\n\n[뉴스 헤드라인]\n" + "\n".join(news_lines[:20]) if news_lines else "")
    )
    client = OpenAI(api_key=api_key)
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "당신은 한국 주식 시장 전문 애널리스트입니다. 한국어로 답변하세요."},
            {"role": "user",   "content": prompt},
        ],
        temperature=0.7,
        max_tokens=1200,
    )
    return resp.choices[0].message.content


def build_html_report(title, summaries, period_label, news_map, ai_summary="") -> str:
    today = datetime.today().strftime("%Y년 %m월 %d일")
    rows = ""
    for s in summaries:
        color = "#c0392b" if s["_chg_pct"] >= 0 else "#2471a3"
        sign  = "▲" if s["_chg_pct"] >= 0 else "▼"
        rows += (
            f'<tr><td style="padding:8px 12px;font-weight:bold">{s["종목"]}</td>'
            f'<td style="padding:8px 12px;text-align:right">{s["현재가"]} 원</td>'
            f'<td style="padding:8px 12px;text-align:right;color:{color};font-weight:bold">'
            f'{sign} {s["전일대비"]} ({s["등락률"]})</td>'
            f'<td style="padding:8px 12px;text-align:right">{s["고가(기간)"]} 원</td>'
            f'<td style="padding:8px 12px;text-align:right">{s["저가(기간)"]} 원</td></tr>'
        )

    news_html = ""
    if news_map:
        blocks = ""
        for sname, articles in news_map.items():
            if not articles:
                continue
            items = ""
            for a in articles:
                link = (f'<a href="{a["url"]}" style="color:#1a5276;text-decoration:none">{a["title"]}</a>'
                        if a["url"] else a["title"])
                meta = (f'<span style="color:#888;font-size:12px">{a["date"]} | {a["source"]}</span>'
                        if (a["date"] or a["source"]) else "")
                summ = (f'<p style="margin:4px 0 0;color:#555;font-size:13px">{a["summary"][:200]}</p>'
                        if a["summary"] else "")
                items += f'<li style="margin-bottom:14px">{link}{"<br>" + meta if meta else ""}{summ}</li>'
            blocks += (f'<div style="margin-bottom:20px">'
                       f'<h4 style="margin:0 0 8px;color:#1a5276;border-left:4px solid #2e86c1;padding-left:8px">{sname}</h4>'
                       f'<ul style="margin:0;padding-left:18px">{items}</ul></div>')
        news_html = f'<h2 style="color:#1a5276;border-bottom:2px solid #aed6f1;padding-bottom:6px">📰 최신 뉴스</h2>{blocks}'

    ai_html = ""
    if ai_summary:
        ai_html = (f'<h2 style="color:#1a5276;border-bottom:2px solid #aed6f1;padding-bottom:6px">🤖 AI 종합 의견</h2>'
                   f'<div style="background:#eaf4fc;border-left:4px solid #2e86c1;padding:16px;border-radius:4px;'
                   f'white-space:pre-wrap;font-size:14px;line-height:1.7">{ai_summary}</div>')

    return textwrap.dedent(f"""<!DOCTYPE html>
<html lang="ko"><head><meta charset="UTF-8">
<style>
  body{{font-family:'Malgun Gothic',Arial,sans-serif;color:#222;max-width:820px;margin:auto;padding:24px}}
  table{{width:100%;border-collapse:collapse;font-size:14px}}
  th{{background:#2e86c1;color:#fff;padding:10px 12px;text-align:center}}
  tr:nth-child(even){{background:#f0f8ff}}
  td{{border-bottom:1px solid #ddd}}
</style></head><body>
<div style="background:#1a5276;color:#fff;padding:24px 28px;border-radius:8px 8px 0 0">
  <h1 style="margin:0;font-size:22px">{title}</h1>
  <p style="margin:6px 0 0;opacity:.8;font-size:13px">기준일: {today} | 조회 기간: {period_label}</p>
</div>
<div style="border:1px solid #d6eaf8;border-top:none;padding:24px;border-radius:0 0 8px 8px">
  <h2 style="color:#1a5276;border-bottom:2px solid #aed6f1;padding-bottom:6px">📊 현재가 요약</h2>
  <table><tr><th>종목</th><th>현재가</th><th>전일대비 (등락률)</th><th>기간 고가</th><th>기간 저가</th></tr>
  {rows}</table>
  {news_html}{ai_html}
  <p style="margin-top:32px;font-size:11px;color:#aaa;text-align:center">
    본 보고서는 Yahoo Finance 데이터 기반 자동 생성 보고서입니다. 투자 권유가 아닙니다.</p>
</div></body></html>""")


# ════════════════════════════════════════════════════════════
# 사이드바
# ════════════════════════════════════════════════════════════
st.sidebar.title("⚙️ 설정")

st.sidebar.subheader("🤖 AI 챗봇 설정")
openai_api_key = st.sidebar.text_input(
    "OpenAI API Key", type="password", placeholder="sk-...",
    help="gpt-4o-mini 챗봇 사용을 위해 API 키를 입력하세요.",
)

st.sidebar.divider()
st.sidebar.subheader("📋 OpenDart 설정")
dart_api_key = st.sidebar.text_input(
    "OpenDart API Key",
    value="d210f90b4f252e82f4dd208e5450acfd9fc37f02",
    type="password",
    help="https://opendart.fss.or.kr 에서 발급받은 API 키입니다.",
)

st.sidebar.divider()
period_map = {"1개월": "1mo", "3개월": "3mo", "6개월": "6mo", "1년": "1y", "2년": "2y"}
selected_period_label = st.sidebar.selectbox("조회 기간", list(period_map.keys()), index=2)
period = period_map[selected_period_label]

selected_names = st.sidebar.multiselect("종목 선택", list(STOCKS.keys()), default=list(STOCKS.keys()))

# ════════════════════════════════════════════════════════════
# 헤더 & 데이터 로드
# ════════════════════════════════════════════════════════════
st.markdown(f"""
<div style="margin-bottom:2rem">
  <h1 style="margin-bottom:4px">📈 국내 주식 대시보드</h1>
  <p style="color:#64748b;font-size:13px;margin:0">
    <span class="badge badge-purple">Yahoo Finance</span>&nbsp;
    <span class="badge badge-purple">OpenDart</span>&nbsp;&nbsp;
    기준일 {datetime.today().strftime('%Y년 %m월 %d일')} &nbsp;|&nbsp; 조회 기간 {selected_period_label}
  </p>
</div>
""", unsafe_allow_html=True)

if not selected_names:
    st.warning("사이드바에서 종목을 하나 이상 선택하세요.")
    st.stop()

selected_tickers = {n: STOCKS[n] for n in selected_names}
ticker_tuple     = tuple(selected_tickers.items())

with st.spinner("주식 데이터를 불러오는 중..."):
    data = load_data(ticker_tuple, period)

if not data:
    st.error("데이터를 불러오지 못했습니다. 잠시 후 다시 시도하세요.")
    st.stop()

# ── 현재가 요약 ──────────────────────────────────────────
summaries  = [get_summary(n, d) for n, d in data.items()]
summary_df = pd.DataFrame(summaries)

st.markdown('<div class="section-header"><span>📊 현재가 요약</span></div>', unsafe_allow_html=True)

# 메트릭 카드 (5열씩 2행)
rows_per = 5
chunks = [summaries[i:i+rows_per] for i in range(0, len(summaries), rows_per)]
for chunk in chunks:
    cols = st.columns(len(chunk))
    for col, s in zip(cols, chunk):
        pct = s["_chg_pct"]
        cls = "metric-up" if pct > 0 else ("metric-down" if pct < 0 else "metric-flat")
        arrow = "▲" if pct > 0 else ("▼" if pct < 0 else "—")
        col.markdown(f"""
        <div class="metric-card">
          <div class="metric-name">{s['종목']}</div>
          <div class="metric-price">{s['현재가']}</div>
          <div class="{cls}">{arrow} {s['등락률']}</div>
          <div style="font-size:11px;color:#475569;margin-top:6px">
            고 {s['고가(기간)']} &nbsp;|&nbsp; 저 {s['저가(기간)']}
          </div>
        </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)
st.divider()

# ════════════════════════════════════════════════════════════
# 탭
# ════════════════════════════════════════════════════════════
tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
    "📉 주가 추이", "🕯️ 캔들차트", "📊 등락률 비교",
    "📰 뉴스", "🤖 AI 챗봇", "📧 이메일 보고서", "📋 공시 정보",
])

CHART_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(255,255,255,0.03)",
    font=dict(family="Inter", color="#94a3b8"),
    xaxis=dict(gridcolor="rgba(255,255,255,0.05)", zerolinecolor="rgba(255,255,255,0.08)"),
    yaxis=dict(gridcolor="rgba(255,255,255,0.05)", zerolinecolor="rgba(255,255,255,0.08)"),
    margin=dict(l=0, r=0, t=16, b=0),
    legend=dict(bgcolor="rgba(255,255,255,0.04)", bordercolor="rgba(255,255,255,0.08)",
                borderwidth=1, font=dict(size=12)),
)

# ── Tab 1: 종가 추이 ─────────────────────────────────────
with tab1:
    st.markdown('<div class="section-header"><span>📉 종가 추이 — 정규화 비교</span></div>', unsafe_allow_html=True)
    st.caption("첫 거래일 종가를 100으로 정규화하여 종목 간 수익률을 비교합니다.")
    fig = go.Figure()
    palette = ["#667eea","#f093fb","#4facfe","#43e97b","#fa709a",
               "#fee140","#a18cd1","#fbc2eb","#84fab0","#8fd3f4"]
    for i, (name, df) in enumerate(data.items()):
        close  = df["Close"].squeeze()
        normed = close / close.iloc[0] * 100
        fig.add_trace(go.Scatter(
            x=normed.index, y=normed.values, mode="lines", name=name,
            line=dict(width=2.5, color=palette[i % len(palette)]),
            hovertemplate=f"<b>{name}</b><br>날짜: %{{x|%Y-%m-%d}}<br>지수: %{{y:.1f}}<extra></extra>",
        ))
    fig.update_layout(
        **CHART_LAYOUT,
        height=480, xaxis_title="날짜", yaxis_title="지수 (시작=100)",
        hovermode="x unified",
    )
    fig.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
    st.plotly_chart(fig, use_container_width=True)

# ── Tab 2: 캔들차트 ──────────────────────────────────────
with tab2:
    st.markdown('<div class="section-header"><span>🕯️ 캔들차트</span></div>', unsafe_allow_html=True)
    candle_name = st.selectbox("종목 선택", list(data.keys()), key="candle")
    df_c = data[candle_name]
    fig2 = go.Figure(go.Candlestick(
        x=df_c.index,
        open=df_c["Open"].squeeze(), high=df_c["High"].squeeze(),
        low=df_c["Low"].squeeze(),   close=df_c["Close"].squeeze(),
        name=candle_name,
        increasing_line_color="#34d399", increasing_fillcolor="#34d399",
        decreasing_line_color="#f87171", decreasing_fillcolor="#f87171",
    ))
    fig2.add_trace(go.Bar(
        x=df_c.index, y=df_c["Volume"].squeeze(), name="거래량",
        marker_color="rgba(102,126,234,0.35)", yaxis="y2",
    ))
    fig2.update_layout(
        **CHART_LAYOUT,
        height=540,
        yaxis=dict(title="주가 (원)", domain=[0.28, 1],
                   gridcolor="rgba(255,255,255,0.05)", color="#94a3b8"),
        yaxis2=dict(title="거래량", domain=[0, 0.22],
                    gridcolor="rgba(255,255,255,0.03)", color="#64748b"),
        xaxis=dict(gridcolor="rgba(255,255,255,0.05)", color="#94a3b8"),
        xaxis_rangeslider_visible=False,
    )
    fig2.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
    st.plotly_chart(fig2, use_container_width=True)

# ── Tab 3: 등락률 비교 ────────────────────────────────────
with tab3:
    st.markdown('<div class="section-header"><span>📊 기간 수익률 비교</span></div>', unsafe_allow_html=True)
    returns = {n: round(float((df["Close"].squeeze().iloc[-1] /
                               df["Close"].squeeze().iloc[0] - 1) * 100), 2)
               for n, df in data.items()}
    ret_df = pd.DataFrame(list(returns.items()), columns=["종목", "수익률(%)"]).sort_values("수익률(%)")
    bar_colors = [
        f"rgba(52,211,153,{min(0.3 + abs(v)/20, 0.9)})" if v >= 0
        else f"rgba(248,113,113,{min(0.3 + abs(v)/20, 0.9)})"
        for v in ret_df["수익률(%)"]
    ]
    fig3 = go.Figure(go.Bar(
        x=ret_df["수익률(%)"], y=ret_df["종목"], orientation="h",
        marker=dict(color=bar_colors,
                    line=dict(color=["rgba(52,211,153,0.8)" if v >= 0 else "rgba(248,113,113,0.8)"
                                     for v in ret_df["수익률(%)"]], width=1)),
        text=[f"{v:+.2f}%" for v in ret_df["수익률(%)"]],
        textposition="outside",
        textfont=dict(color="#e2e8f0", size=12),
    ))
    fig3.update_layout(
        **CHART_LAYOUT,
        height=440,
        xaxis_title="수익률 (%)",
        margin=dict(l=0, r=70, t=16, b=0),
        xaxis=dict(**CHART_LAYOUT["xaxis"], zeroline=True, zerolinecolor="rgba(255,255,255,0.15)", zerolinewidth=2),
    )
    st.plotly_chart(fig3, use_container_width=True)
    st.caption(f"* 수익률은 조회 기간({selected_period_label}) 첫 거래일 대비 최종 거래일 종가 기준입니다.")

# ── Tab 4: 뉴스 ──────────────────────────────────────────
with tab4:
    st.markdown('<div class="section-header"><span>📰 기업 뉴스</span></div>', unsafe_allow_html=True)
    col_l, col_r = st.columns(2)
    with col_l:
        news_stock = st.selectbox("종목 선택", list(selected_tickers.keys()), key="news_stock")
    with col_r:
        news_count = st.slider("종목당 뉴스 수", 3, 10, 5, key="news_count")

    with st.spinner("뉴스를 수집하는 중..."):
        news_data = load_news(ticker_tuple, max_per_stock=news_count)

    show_all = st.checkbox("전체 종목 뉴스 보기", value=False)

    if show_all:
        for sname, articles in news_data.items():
            if not articles:
                continue
            with st.expander(f"**{sname}** — {len(articles)}건", expanded=False):
                for a in articles:
                    _t = f"[{a['title']}]({a['url']})" if a["url"] else a["title"]
                    st.markdown(f"#### {_t}")
                    meta = []
                    if a["date"]:   meta.append(f"🕒 {a['date']}")
                    if a["source"]: meta.append(f"📰 {a['source']}")
                    if meta: st.caption("  |  ".join(meta))
                    if a["summary"]: st.write(a["summary"])
                    st.divider()
    else:
        articles = news_data.get(news_stock, [])
        if not articles:
            st.info(f"**{news_stock}** 의 뉴스를 가져오지 못했습니다.")
        else:
            st.markdown(f"**{news_stock}** 최신 뉴스 **{len(articles)}건**")
            for a in articles:
                with st.container(border=True):
                    _t = f"[{a['title']}]({a['url']})" if a["url"] else a["title"]
                    st.markdown(f"#### {_t}")
                    meta = []
                    if a["date"]:   meta.append(f"🕒 {a['date']}")
                    if a["source"]: meta.append(f"📰 {a['source']}")
                    if meta: st.caption("  |  ".join(meta))
                    if a["summary"]: st.write(a["summary"])

    if st.button("🔄 뉴스 새로고침"):
        load_news.clear()
        st.rerun()

# ── Tab 5: AI 챗봇 ────────────────────────────────────────
with tab5:
    st.markdown('<div class="section-header"><span>🤖 AI 주식 챗봇</span></div>', unsafe_allow_html=True)
    st.caption("주식 데이터 · 최신 뉴스 · PDF 내용을 모두 참고하여 답변합니다. (gpt-4o-mini)")

    if not openai_api_key:
        st.info("사이드바에서 OpenAI API Key를 입력하면 챗봇을 사용할 수 있습니다.")
    else:
        uploaded_pdf = st.file_uploader("PDF 파일 업로드 (선택)", type=["pdf"],
                                        help="업로드하면 PDF 내용도 참고하여 답변합니다.")
        pdf_context = ""
        if uploaded_pdf:
            if st.session_state.get("pdf_name") != uploaded_pdf.name:
                with st.spinner("PDF 텍스트 추출 중..."):
                    raw = extract_pdf_text(uploaded_pdf)
                    st.session_state.pdf_text = raw[:12000]
                    st.session_state.pdf_name = uploaded_pdf.name
                    st.session_state.chat_messages = []
            pdf_context = f"\n\n[업로드된 PDF: {st.session_state.pdf_name}]\n{st.session_state.pdf_text}"
            st.success(f"📄 **{uploaded_pdf.name}** 로드 완료 ({len(st.session_state.pdf_text):,}자)")
        else:
            st.session_state.pop("pdf_text", None)
            st.session_state.pop("pdf_name", None)

        with st.spinner("뉴스 데이터 준비 중..."):
            chat_news = load_news(ticker_tuple, max_per_stock=5)

        stock_context = build_stock_context(summaries, selected_period_label)
        news_context  = build_news_context(chat_news)

        SYSTEM_PROMPT = (
            "당신은 한국 주식 시장 전문 AI 어시스턴트입니다.\n"
            "아래 제공된 실시간 주식 데이터, 최신 뉴스, 업로드된 PDF 문서를 종합하여 질문에 답변하세요.\n"
            "데이터에 없는 내용은 일반 금융 지식으로 보완하되, 투자 권유는 하지 마세요.\n"
            "답변은 한국어로 간결하고 명확하게 작성하세요.\n\n"
            f"{stock_context}\n{news_context}{pdf_context}"
        )

        if "chat_messages" not in st.session_state:
            st.session_state.chat_messages = []

        col_btn, col_info = st.columns([1, 5])
        with col_btn:
            if st.button("대화 초기화"):
                st.session_state.chat_messages = []
                st.rerun()
        with col_info:
            sources = ["주식 데이터"]
            if news_context: sources.append("최신 뉴스")
            if pdf_context:  sources.append("PDF")
            st.caption(f"참고 중인 데이터: {' · '.join(sources)}")

        for msg in st.session_state.chat_messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        hint = "PDF·뉴스·주식에 대해 질문하세요." if (uploaded_pdf or news_context) else "주식에 대해 궁금한 점을 물어보세요."
        user_input = st.chat_input(hint)

        if user_input:
            st.session_state.chat_messages.append({"role": "user", "content": user_input})
            with st.chat_message("user"):
                st.markdown(user_input)
            with st.chat_message("assistant"):
                with st.spinner("답변 생성 중..."):
                    try:
                        client = OpenAI(api_key=openai_api_key)
                        response = client.chat.completions.create(
                            model="gpt-4o-mini",
                            messages=[{"role": "system", "content": SYSTEM_PROMPT},
                                      *st.session_state.chat_messages],
                            temperature=0.7, max_tokens=1024,
                        )
                        answer = response.choices[0].message.content
                        st.markdown(answer)
                        st.session_state.chat_messages.append({"role": "assistant", "content": answer})
                    except Exception as e:
                        st.error(f"오류가 발생했습니다: {e}")

# ── Tab 6: 이메일 보고서 ──────────────────────────────────
with tab6:
    st.markdown('<div class="section-header"><span>📧 이메일 보고서 발송</span></div>', unsafe_allow_html=True)
    st.caption("수집된 주식 데이터와 뉴스를 바탕으로 보고서를 생성하고 이메일로 발송합니다.")

    with st.expander("📮 SMTP 계정 설정", expanded=True):
        c1, c2 = st.columns(2)
        with c1:
            smtp_sender    = st.text_input("발신자 이메일 (Gmail)", placeholder="example@gmail.com", key="smtp_sender")
            smtp_password  = st.text_input("앱 비밀번호", type="password", placeholder="16자리 앱 비밀번호",
                                           key="smtp_password",
                                           help="Google 계정 → 보안 → 2단계 인증 → 앱 비밀번호")
        with c2:
            smtp_recipient = st.text_input("수신자 이메일", placeholder="recipient@example.com", key="smtp_recipient")
            smtp_host      = st.selectbox("SMTP 서버", ["smtp.gmail.com", "smtp.naver.com", "smtp.daum.net"], key="smtp_host")
            smtp_port      = st.number_input("SMTP 포트", value=587, step=1, key="smtp_port")

    with st.expander("📋 보고서 옵션", expanded=True):
        ca, cb = st.columns(2)
        with ca:
            report_title       = st.text_input("보고서 제목", value="국내 주식 시장 동향 보고서")
            include_news       = st.checkbox("뉴스 포함", value=True)
        with cb:
            news_per_stock     = st.slider("종목당 뉴스 수", 1, 5, 3, key="report_news_count")
            include_ai_summary = st.checkbox("AI 종합 의견 포함 (API Key 필요)", value=bool(openai_api_key))

    col_prev, col_send = st.columns(2)

    with col_prev:
        if st.button("👁️ 보고서 미리보기", use_container_width=True):
            with st.spinner("보고서 생성 중..."):
                preview_news = load_news(ticker_tuple, max_per_stock=news_per_stock) if include_news else {}
                ai_text = ""
                if include_ai_summary and openai_api_key:
                    try:
                        ai_text = generate_ai_summary(summaries, preview_news, selected_period_label, openai_api_key)
                    except Exception as e:
                        st.warning(f"AI 의견 생성 실패: {e}")
                st.session_state["report_html"] = build_html_report(
                    report_title, summaries, selected_period_label, preview_news, ai_text)
            st.success("보고서가 생성되었습니다. 아래에서 확인하세요.")

    with col_send:
        if st.button("📨 이메일 발송", type="primary", use_container_width=True):
            if not all([smtp_sender, smtp_password, smtp_recipient]):
                st.error("발신자 이메일, 앱 비밀번호, 수신자 이메일을 모두 입력하세요.")
            else:
                with st.spinner("보고서 생성 및 발송 중..."):
                    try:
                        send_news = load_news(ticker_tuple, max_per_stock=news_per_stock) if include_news else {}
                        ai_text = ""
                        if include_ai_summary and openai_api_key:
                            ai_text = generate_ai_summary(summaries, send_news, selected_period_label, openai_api_key)
                        html = build_html_report(report_title, summaries, selected_period_label, send_news, ai_text)
                        st.session_state["report_html"] = html

                        msg = MIMEMultipart("alternative")
                        msg["Subject"] = f"[주식 보고서] {report_title} ({datetime.today().strftime('%Y-%m-%d')})"
                        msg["From"]    = smtp_sender
                        msg["To"]      = smtp_recipient
                        msg.attach(MIMEText(html, "html", "utf-8"))

                        with smtplib.SMTP(smtp_host, int(smtp_port)) as server:
                            server.ehlo()
                            server.starttls()
                            server.login(smtp_sender, smtp_password)
                            server.sendmail(smtp_sender, smtp_recipient, msg.as_string())
                        st.success(f"✅ **{smtp_recipient}** 으로 보고서가 발송되었습니다!")
                    except smtplib.SMTPAuthenticationError:
                        st.error("인증 실패: 이메일 주소 또는 앱 비밀번호를 확인하세요.")
                    except smtplib.SMTPException as e:
                        st.error(f"SMTP 오류: {e}")
                    except Exception as e:
                        st.error(f"발송 실패: {e}")

    if "report_html" in st.session_state:
        st.divider()
        st.markdown("#### 📄 보고서 미리보기")
        st.components.v1.html(st.session_state["report_html"], height=800, scrolling=True)

# ── Tab 7: 공시 정보 (OpenDart) ───────────────────────────
with tab7:
    st.markdown('<div class="section-header"><span>📋 기업 공시 정보 (OpenDart)</span></div>', unsafe_allow_html=True)
    st.caption("금융감독원 전자공시시스템(DART)에서 기업 공시를 조회합니다.")

    try:
        code_index = load_corpcode(CORPCODE_PATH)
    except Exception as e:
        st.error(f"corpcode.csv 파일을 불러오지 못했습니다: {e}")
        st.stop()

    if not dart_api_key:
        st.info("사이드바에서 **OpenDart API Key**를 입력하면 공시 정보를 조회할 수 있습니다.")
    else:
        col_l, col_r = st.columns(2)
        with col_l:
            dart_stock   = st.selectbox("종목 선택",
                                        [n for n in selected_names if n in STOCK_TO_DART],
                                        key="dart_stock")
        with col_r:
            pblntf_label = st.selectbox("공시 유형", list(PBLNTF_OPTIONS.keys()), key="pblntf_label")

        col_d1, col_d2, col_cnt = st.columns([2, 2, 1])
        with col_d1:
            bgn_date = st.date_input("시작일",
                                     value=pd.Timestamp.today() - pd.Timedelta(days=90),
                                     key="dart_bgn")
        with col_d2:
            end_date = st.date_input("종료일", value=pd.Timestamp.today(), key="dart_end")
        with col_cnt:
            page_count = st.number_input("조회 건수", min_value=5, max_value=100, value=20, step=5, key="dart_cnt")

        if st.button("🔍 공시 조회", type="primary"):
            dart_name = STOCK_TO_DART.get(dart_stock, dart_stock)
            corp_code = find_corp_code(dart_name, code_index)

            if not corp_code:
                st.error(f"**{dart_stock}** 의 corp_code를 찾지 못했습니다.")
            else:
                bgn_de = bgn_date.strftime("%Y%m%d")
                end_de = end_date.strftime("%Y%m%d")

                # 기업 개요 + 공시 목록 병렬 조회
                with st.spinner("공시 정보 조회 중..."):
                    try:
                        with ThreadPoolExecutor(max_workers=2) as ex:
                            f_info = ex.submit(fetch_company_info, dart_api_key, corp_code)
                            f_list = ex.submit(fetch_disclosures, dart_api_key, corp_code,
                                               bgn_de, end_de,
                                               PBLNTF_OPTIONS[pblntf_label], int(page_count))
                            info   = f_info.result()
                            result = f_list.result()
                    except requests.exceptions.Timeout:
                        st.error("요청 시간이 초과되었습니다. 잠시 후 다시 시도하세요.")
                        st.stop()
                    except Exception as e:
                        st.error(f"공시 조회 실패: {e}")
                        st.stop()

                # 기업 개요
                if info.get("status") == "000":
                    with st.expander("🏢 기업 개요", expanded=False):
                        ci = {
                            "회사명":   info.get("corp_name", ""),
                            "영문명":   info.get("corp_name_eng", ""),
                            "종목코드": info.get("stock_code", ""),
                            "법인구분": info.get("corp_cls", ""),
                            "대표이사": info.get("ceo_nm", ""),
                            "업종":     info.get("induty_code", ""),
                            "홈페이지": info.get("hm_url", ""),
                            "주소":     info.get("adres", ""),
                            "결산월":   info.get("acc_mt", ""),
                        }
                        st.table(pd.DataFrame(list(ci.items()), columns=["항목", "내용"]))

                # 공시 목록
                status = result.get("status")
                if status == "000":
                    items = result.get("list", [])
                    if not items:
                        st.info("조회된 공시가 없습니다.")
                    else:
                        st.success(f"**{dart_stock}** 공시 **{len(items)}건** 조회 완료")
                        for item in items:
                            rcept_no  = item.get("rcept_no", "")
                            rcept_dt  = item.get("rcept_dt", "")
                            report_nm = item.get("report_nm", "")
                            flr_nm    = item.get("flr_nm", "")
                            rm        = item.get("rm", "")
                            dart_url  = f"https://dart.fss.or.kr/dsaf001/main.do?rcpNo={rcept_no}"
                            try:
                                dt_str = datetime.strptime(rcept_dt, "%Y%m%d").strftime("%Y-%m-%d")
                            except Exception:
                                dt_str = rcept_dt

                            with st.container(border=True):
                                c1, c2 = st.columns([5, 1])
                                with c1:
                                    st.markdown(f"**[{report_nm}]({dart_url})**")
                                    meta = f"🕒 {dt_str}"
                                    if flr_nm: meta += f"  |  📝 {flr_nm}"
                                    if rm:     meta += f"  |  ⚠️ {rm}"
                                    st.caption(meta)
                                with c2:
                                    st.markdown(
                                        f'<a href="{dart_url}" target="_blank">'
                                        f'<button style="padding:4px 10px;border-radius:4px;border:1px solid #2e86c1;'
                                        f'background:#eaf4fc;color:#1a5276;cursor:pointer;font-size:12px">원문 보기</button>'
                                        f'</a>',
                                        unsafe_allow_html=True,
                                    )
                elif status == "010":
                    st.warning("조회된 공시가 없습니다.")
                else:
                    st.error(f"API 오류 [{status}]: {result.get('message', '알 수 없는 오류')}")
