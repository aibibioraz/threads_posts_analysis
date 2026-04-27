import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import re
from collections import Counter
import warnings
import html

warnings.filterwarnings("ignore")

st.set_page_config(
    page_title="Freedom Ecosystem · Analytics",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

GREEN      = "#27AE60"
TEAL       = "#1ABC9C"
DARK_GREEN = "#1E8449"
LIGHT_TEAL = "#17A589"
BG_PAGE    = "#F0FAF7"
BG_CARD    = "#FFFFFF"
BG_CARD2   = "#E8F8F2"
TEXT_MAIN  = "#12352A"
TEXT_MUTED = "#4A7C68"
ACCENT     = "#0E8C6A"
NEG_RED    = "#E74C3C"
NEUT_AMBER = "#E67E22"

_XAXIS = dict(
    gridcolor="rgba(26,188,156,0.13)",
    linecolor="rgba(26,188,156,0.27)",
    tickfont=dict(family="JetBrains Mono", size=10, color=TEXT_MUTED),
    title_font=dict(color=TEXT_MUTED, size=11)
)

_YAXIS = dict(
    gridcolor="rgba(26,188,156,0.13)",
    linecolor="rgba(26,188,156,0.27)",
    tickfont=dict(family="JetBrains Mono", size=10, color=TEXT_MUTED),
    title_font=dict(color=TEXT_MUTED, size=11)
)

_LEGEND = dict(
    bgcolor=BG_CARD,
    bordercolor="rgba(26,188,156,0.33)",
    borderwidth=1,
    font=dict(size=11, color=TEXT_MUTED)
)

_COLORWAY = [GREEN, TEAL, DARK_GREEN, LIGHT_TEAL, "#16A085", "#1D8348", "#148F77"]


def PL(height=400, title=None, legend_extra=None, xaxis_extra=None, yaxis_extra=None, **kwargs):
    leg = dict(**_LEGEND)
    if legend_extra:
        leg.update(legend_extra)

    xa = dict(**_XAXIS)
    if xaxis_extra:
        xa.update(xaxis_extra)

    ya = dict(**_YAXIS)
    if yaxis_extra:
        ya.update(yaxis_extra)

    out = dict(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Syne, sans-serif", color=TEXT_MAIN),
        colorway=_COLORWAY,
        legend=leg,
        margin=dict(l=16, r=16, t=40, b=16),
        xaxis=xa,
        yaxis=ya,
        height=height,
    )

    if title:
        out["title"] = dict(text=title, font=dict(size=14, color=TEXT_MUTED))

    out.update(kwargs)
    return out


SENT_COLORS = {
    "Positive":    GREEN,
    "Negative":    NEG_RED,
    "Neutral":     NEUT_AMBER,
    "Позитив":     GREEN,
    "Негатив":     NEG_RED,
    "Нейтрально":  NEUT_AMBER,
}

relevance_labels = {
    "post":          "Freedom в посте",
    "comments_only": "Freedom только в комментариях",
    "irrelevant":    "Нерелевантно",
}

post_type_labels = {
    "Complaint":  "Жалоба",
    "Experience": "Опыт",
    "News":       "Новость",
    "Question":   "Вопрос",
    "Praise":     "Похвала",
    "Comparison": "Сравнение",
    "Review":     "Отзыв",
}

sentiment_labels = {
    "Positive": "Позитив",
    "Negative": "Негатив",
    "Neutral":  "Нейтрально",
}

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=JetBrains+Mono:wght@300;400;500&display=swap');

html, body, [class*="css"] {{
    font-family: 'Syne', sans-serif;
    background-color: {BG_PAGE};
    color: {TEXT_MAIN};
}}

.stApp {{
    background: radial-gradient(ellipse at 15% 10%, {TEAL}18 0%, transparent 45%),
                radial-gradient(ellipse at 85% 90%, {GREEN}12 0%, transparent 45%),
                {BG_PAGE};
}}

[data-testid="stSidebar"] {{
    background: linear-gradient(180deg, #FFFFFF 0%, {BG_CARD2} 100%);
    border-right: 2px solid {TEAL}44;
}}

[data-testid="stSidebar"] .stMarkdown h2,
[data-testid="stSidebar"] .stMarkdown h3 {{
    color: {TEAL};
    font-weight: 800;
}}

[data-testid="stSidebar"] label {{
    color: {ACCENT} !important;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.75rem;
    letter-spacing: 0.06em;
    text-transform: uppercase;
}}

div[data-testid="metric-container"] {{
    background: {BG_CARD};
    border: 1px solid {TEAL}55;
    border-radius: 16px;
    padding: 20px;
    box-shadow: 0 2px 16px {TEAL}20;
}}

div[data-testid="metric-container"] label {{
    color: {TEXT_MUTED} !important;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem !important;
    letter-spacing: 0.1em;
    text-transform: uppercase;
}}

div[data-testid="metric-container"] [data-testid="stMetricValue"] {{
    color: {DARK_GREEN} !important;
    font-size: 2rem !important;
    font-weight: 800 !important;
}}

.stTabs [data-baseweb="tab-list"] {{
    background: {BG_CARD2};
    border-radius: 12px;
    gap: 4px;
    padding: 4px;
    border: 1px solid {TEAL}33;
}}

.stTabs [data-baseweb="tab"] {{
    background: transparent;
    border-radius: 8px;
    color: {TEXT_MUTED};
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.8rem;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    padding: 8px 20px;
    border: none;
}}

.stTabs [aria-selected="true"] {{
    background: linear-gradient(135deg, {GREEN}22, {TEAL}22) !important;
    color: {DARK_GREEN} !important;
    box-shadow: 0 2px 8px {TEAL}33;
}}

h1, h2, h3 {{
    color: {TEXT_MAIN};
    letter-spacing: -0.03em;
}}

h1 {{
    font-weight: 800;
    font-size: 2.4rem;
}}

h2 {{
    font-weight: 700;
    color: {TEAL};
}}

h3 {{
    font-weight: 600;
    color: {LIGHT_TEAL};
}}

hr {{
    border-color: {TEAL}33;
    margin: 1.5rem 0;
}}

[data-testid="stDataFrame"] {{
    background: {BG_CARD};
    border-radius: 12px;
    border: 1px solid {TEAL}33;
}}

.stSelectbox div[data-baseweb="select"] > div,
.stMultiSelect div[data-baseweb="select"] > div {{
    background: {BG_CARD};
    border-color: {TEAL}66;
    border-radius: 8px;
    color: {TEXT_MAIN};
}}

.hero-banner {{
    background: linear-gradient(135deg, {BG_CARD} 0%, {TEAL}1A 50%, {BG_CARD2} 100%);
    border: 1px solid {TEAL}44;
    border-radius: 20px;
    padding: 28px 36px;
    margin-bottom: 24px;
    box-shadow: 0 8px 40px {TEAL}15;
}}

.hero-subtitle {{
    color: {TEXT_MUTED};
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.8rem;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    margin-bottom: 4px;
}}

.hero-title {{
    font-size: 2.2rem;
    font-weight: 800;
    background: linear-gradient(90deg, {DARK_GREEN}, {TEAL}, {GREEN});
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    letter-spacing: -0.04em;
    margin: 0;
}}

.insight-card {{
    background:{BG_CARD};
    border:1px solid {TEAL}44;
    border-radius:16px;
    padding:18px 22px;
    margin-bottom:14px;
    box-shadow:0 4px 20px {TEAL}15;
    color:{TEXT_MAIN};
    font-size:0.95rem;
}}

/* ── Unified post card styles (used in render_post_cards + tab_raw) ── */
.post-card {{
    background: #FFFFFF;
    border: 1px solid rgba(26,188,156,0.18);
    border-radius: 18px;
    padding: 22px 26px;
    margin-bottom: 18px;
    box-shadow: 0 6px 24px rgba(20,80,70,0.10);
}}
.post-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 14px;
    gap: 12px;
    flex-wrap: wrap;
}}
.post-user {{
    font-weight: 800;
    color: #0066CC;
    font-size: 1rem;
}}
.post-date {{
    color: #7A8A9A;
    font-size: 0.78rem;
    font-family: 'JetBrains Mono', monospace;
}}
.post-link {{
    color: #0066CC;
    text-decoration: none;
    font-size: 0.82rem;
    margin-left: 12px;
    font-weight: 600;
}}
.badge-row {{
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    align-items: center;
}}
.badge {{
    padding: 4px 12px;
    border-radius: 999px;
    font-size: 0.72rem;
    font-weight: 700;
    display: inline-block;
    white-space: nowrap;
}}
.badge-positive  {{ background:#E5F8EA; color:#178A3B; }}
.badge-negative  {{ background:#FFE8E6; color:#D93025; }}
.badge-neutral   {{ background:#E8F2FF; color:#1A73E8; }}
.badge-type      {{ background:#F3E5FA; color:#7B1FA2; }}
.badge-product   {{ background:#E3F2FD; color:#0B69C7; }}
.post-text {{
    color: #17212B;
    font-size: 0.95rem;
    line-height: 1.65;
    margin-top: 12px;
    margin-bottom: 18px;
}}
.post-footer {{
    border-top: 1px solid #EEF2F6;
    padding-top: 12px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    color: #667085;
    font-size: 0.82rem;
    flex-wrap: wrap;
    gap: 10px;
}}
.post-metrics {{
    display: flex;
    gap: 18px;
    flex-wrap: wrap;
}}
.relevant-ok {{ color:#159947; font-weight:700; }}
.relevant-no {{ color:#F04438; font-weight:700; }}
.comments-block {{
    margin-top: 12px;
    max-height: 140px;
    overflow-y: auto;
    padding: 10px;
    border-radius: 10px;
    background: #F7FBFF;
    border: 1px solid #E3F2FD;
}}
.comment-item {{
    margin-bottom: 8px;
}}
.comment-user {{
    font-weight: 600;
    color: #1565C0;
}}
.comment-text {{
    font-size: 13px;
    color: #0D1B2A;
}}

::-webkit-scrollbar {{ width: 6px; }}
::-webkit-scrollbar-track {{ background: {BG_PAGE}; }}
::-webkit-scrollbar-thumb {{ background: {TEAL}66; border-radius: 3px; }}
</style>
""", unsafe_allow_html=True)


# ── Data loading ──────────────────────────────────────────────────────────────
@st.cache_data(show_spinner=False)
def load_data():
    try:
        posts = pd.read_csv("posts.csv", parse_dates=["date"], low_memory=False)
    except Exception:
        posts = pd.DataFrame()

    try:
        comments = pd.read_csv("comments.csv", parse_dates=["date"], low_memory=False)
    except Exception:
        comments = pd.DataFrame()

    for df in [posts, comments]:
        for col in ["sentiment", "product", "post_type", "relevance_type"]:
            if col in df.columns:
                df[col] = df[col].astype(str).str.strip()

    return posts, comments


posts_raw, comments_raw = load_data()
no_posts    = posts_raw.empty
no_comments = comments_raw.empty

# ── Sidebar filters ───────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🛡️ Freedom\nEcosystem Analytics")
    st.markdown("---")
    st.markdown("### ФИЛЬТРЫ")

    date_range = None
    if not no_posts and "date" in posts_raw.columns:
        min_d = posts_raw["date"].dropna().min()
        max_d = posts_raw["date"].dropna().max()

        if pd.notna(min_d) and pd.notna(max_d):
            # FIX: handle the case where user picks only one date (returns single value)
            raw_range = st.date_input(
                "Период",
                value=(min_d.date(), max_d.date()),
                min_value=min_d.date(),
                max_value=max_d.date()
            )
            # Normalize to always be a 2-tuple
            if isinstance(raw_range, (list, tuple)) and len(raw_range) == 2:
                date_range = (raw_range[0], raw_range[1])
            elif isinstance(raw_range, (list, tuple)) and len(raw_range) == 1:
                date_range = (raw_range[0], max_d.date())
            else:
                # single date object
                date_range = (raw_range, max_d.date())

    all_products_list = []
    if not no_posts and "product" in posts_raw.columns:
        all_products_list = sorted(posts_raw["product"].dropna().unique().tolist())

    sel_product = st.selectbox("Продукт", ["Все"] + all_products_list)

    relevance_options = ["Все"]
    if not no_posts and "relevance_type" in posts_raw.columns:
        relevance_options += sorted(posts_raw["relevance_type"].dropna().unique().tolist())

    sel_relevance = st.selectbox(
        "Релевантность",
        relevance_options,
        help="post = Freedom в посте; comments_only = Freedom только в комментариях"
    )

    st.markdown("---")
    st.markdown(f"""
    <div style="font-family:'JetBrains Mono';font-size:0.65rem;color:{TEXT_MUTED};line-height:1.8">
    📊 Постов: <b style="color:{ACCENT}">{len(posts_raw):,}</b><br>
    💬 Комментариев: <b style="color:{ACCENT}">{len(comments_raw):,}</b>
    </div>
    """, unsafe_allow_html=True)

    # FIX: track filter state to reset pagination when filters change
    filter_state = (str(date_range), sel_product, sel_relevance)
    if st.session_state.get("_last_filter_state") != filter_state:
        st.session_state["_last_filter_state"] = filter_state
        for key in list(st.session_state.keys()):
            if key.endswith("_page"):
                st.session_state[key] = 0


# ── Filter helper ─────────────────────────────────────────────────────────────
def apply_filters(df, is_comments=False):
    """Apply sidebar filters. For comments, skip product/relevance if columns absent."""
    if df.empty:
        return df

    d = df.copy()

    if date_range and "date" in d.columns:
        d["date"] = pd.to_datetime(d["date"], errors="coerce")
        d = d[
            (d["date"].dt.date >= date_range[0]) &
            (d["date"].dt.date <= date_range[1])
        ]

    # Only filter by product/relevance if the column actually exists
    if sel_product != "Все" and "product" in d.columns:
        d = d[d["product"] == sel_product]

    if sel_relevance != "Все" and "relevance_type" in d.columns:
        d = d[d["relevance_type"] == sel_relevance]

    return d


posts    = apply_filters(posts_raw)
comments = apply_filters(comments_raw, is_comments=True)

# ── Hero banner ───────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="hero-banner">
  <div class="hero-subtitle">Threads Social Intelligence Platform</div>
  <div class="hero-title">Freedom Ecosystem Analytics</div>
  <div style="color:{TEXT_MUTED};font-size:0.85rem;margin-top:8px;font-family:'JetBrains Mono'">
    Анализ постов, комментариев, жалоб, сравнений и тональности продуктов Freedom
  </div>
</div>
""", unsafe_allow_html=True)

# ── KPI row ───────────────────────────────────────────────────────────────────
k1, k2, k3, k4, k5 = st.columns(5)

total_posts = len(posts)
total_coms  = len(comments)

complaints_count = (
    (posts["post_type"].astype(str) == "Complaint").sum()
    if not posts.empty and "post_type" in posts.columns else 0
)

comparisons_count = (
    (posts["post_type"].astype(str) == "Comparison").sum()
    if not posts.empty and "post_type" in posts.columns else 0
)

neg_rate_p = (
    (posts["sentiment"].astype(str).str.capitalize() == "Negative").mean() * 100
    if not posts.empty and "sentiment" in posts.columns else 0
)

k1.metric("📄 Постов",       f"{total_posts:,}")
k2.metric("💬 Комментариев", f"{total_coms:,}")
k3.metric("⚠️ Жалоб",        f"{complaints_count:,}")
k4.metric("⚔️ Сравнений",    f"{comparisons_count:,}")
k5.metric("🔴 Негатив",      f"{neg_rate_p:.1f}%")

st.markdown("<br>", unsafe_allow_html=True)


# ── Shared badge helpers ──────────────────────────────────────────────────────
def _badge_sentiment_html(sentiment: str) -> str:
    s = str(sentiment).capitalize()
    cls_map = {"Positive": "badge-positive", "Negative": "badge-negative", "Neutral": "badge-neutral"}
    cls = cls_map.get(s, "badge-neutral")
    label = sentiment_labels.get(s, s)
    return f'<span class="badge {cls}">{label}</span>'


def _relevance_html(value: str) -> str:
    v = str(value)
    if v in ("post", "comments_only"):
        return f'<span class="relevant-ok">● {relevance_labels.get(v, v)}</span>'
    return f'<span class="relevant-no">○ {relevance_labels.get(v, v)}</span>'


# ── render_post_cards ─────────────────────────────────────────────────────────
def render_post_cards(df, title="Примеры постов", page_key="posts_page", page_size=10):
    st.markdown(f"### {title}")

    if df.empty:
        st.info("Нет постов для отображения.")
        return

    total       = len(df)
    total_pages = max(1, (total + page_size - 1) // page_size)

    if page_key not in st.session_state:
        st.session_state[page_key] = 0

    page  = st.session_state[page_key]
    start = page * page_size
    end   = start + page_size
    page_df = df.iloc[start:end]

    for _, row in page_df.iterrows():
        sent      = str(row.get("sentiment", "")).capitalize()
        post_type = str(row.get("post_type", ""))
        product   = html.escape(str(row.get("product", "")))
        username  = html.escape(str(row.get("username", "unknown")).lstrip("@"))
        text      = html.escape(str(row.get("text", "")))

        sent_badge = _badge_sentiment_html(sent)
        type_ru    = html.escape(post_type_labels.get(post_type, post_type))

        date_str = str(row.get("date", ""))[:10] if pd.notna(row.get("date", pd.NaT)) else "N/A"

        relevance_raw  = str(row.get("relevance_type", ""))
        relevance_html = _relevance_html(relevance_raw)

        url     = row.get("url", "")
        url_esc = html.escape(str(url)) if isinstance(url, str) else ""
        url_link = (
            f'<a href="{url_esc}" target="_blank" class="post-link">🔗 View on Threads</a>'
            if url_esc.strip() else ""
        )

        likes   = int(row.get("like_count",  0)) if pd.notna(row.get("like_count",  0)) else 0
        replies = int(row.get("reply_count", 0)) if pd.notna(row.get("reply_count", 0)) else 0

        # Comments for this post
        comments_block = ""
        post_id = row.get("threads_id")
        if post_id is not None and not comments.empty and "parent_threads_id" in comments.columns:
            post_comments = comments[comments["parent_threads_id"] == post_id].head(10)

            if not post_comments.empty:
                items_html = ""
                for _, c in post_comments.iterrows():
                    c_user = html.escape(str(c.get("username", "")))
                    c_text = html.escape(str(c.get("text", "")))
                    items_html += f"""
                    <div class="comment-item">
                        <span class="comment-user">@{c_user}</span>
                        <div class="comment-text">{c_text}</div>
                    </div>"""

                comments_block = f'<div class="comments-block">{items_html}</div>'

        st.markdown(f"""
<div class="post-card">
    <div class="post-header">
        <div class="badge-row">
            <span class="post-user">@{username}</span>
            {sent_badge}
            <span class="badge badge-type">{type_ru}</span>
            <span class="badge badge-product">{product}</span>
        </div>
        <div>
            <span class="post-date">{date_str}</span>
            {url_link}
        </div>
    </div>
    <div class="post-text">{text}</div>
    {comments_block}
    <div class="post-footer">
        <div class="post-metrics">
            <span>❤️ {likes} likes</span>
            <span>💬 {replies} replies</span>
        </div>
        <div>{relevance_html}</div>
    </div>
</div>
""", unsafe_allow_html=True)

    nav1, nav2, nav3 = st.columns([1, 2, 1])

    with nav1:
        if st.button("← Назад", disabled=(page == 0), key=f"{page_key}_prev"):
            st.session_state[page_key] = max(0, page - 1)
            st.rerun()

    with nav2:
        st.markdown(f"""
        <div style="text-align:center;color:#546E7A;font-size:13px;padding-top:8px">
            Страница {page + 1} из {total_pages} · {start + 1}–{min(end, total)} из {total}
        </div>
        """, unsafe_allow_html=True)

    with nav3:
        if st.button("Вперёд →", disabled=(page >= total_pages - 1), key=f"{page_key}_next"):
            st.session_state[page_key] = min(total_pages - 1, page + 1)
            st.rerun()


# ── Tabs ──────────────────────────────────────────────────────────────────────
tab_ov, tab_complaints, tab_compare, tab_insights, tab_raw = st.tabs([
    "ОБЗОР", "ЖАЛОБЫ", "СРАВНЕНИЯ", "ИНСАЙТЫ", "ДАННЫЕ"
])

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 1 · ОБЗОР
# ═══════════════════════════════════════════════════════════════════════════════
with tab_ov:
    if no_posts:
        st.warning("Загрузите posts.csv в корень проекта.")
    else:
        st.markdown("## Общий обзор")

        c1, c2 = st.columns(2)

        with c1:
            st.markdown("### Типы постов")
            if "post_type" in posts.columns:
                pt = posts["post_type"].value_counts().reset_index()
                pt.columns = ["type", "count"]
                pt["type_ru"] = pt["type"].map(post_type_labels).fillna(pt["type"])

                fig = px.bar(
                    pt, x="count", y="type_ru", orientation="h",
                    color="count",
                    color_continuous_scale=[[0, "rgba(39,174,96,0.35)"], [1, TEAL]]
                )
                fig.update_layout(**PL(
                    height=360, title="Распределение типов постов",
                    coloraxis_showscale=False,
                    yaxis_extra=dict(autorange="reversed", title="")
                ))
                fig.update_traces(marker_line_width=0)
                st.plotly_chart(fig, use_container_width=True)

        with c2:
            st.markdown("### Топ продуктов")
            if "product" in posts.columns:
                top_products = posts["product"].value_counts().head(10).reset_index()
                top_products.columns = ["product", "count"]

                fig = px.bar(
                    top_products, x="count", y="product", orientation="h",
                    color="count",
                    color_continuous_scale=[[0, "rgba(26,188,156,0.35)"], [1, DARK_GREEN]]
                )
                fig.update_layout(**PL(
                    height=360, title="Самые обсуждаемые продукты",
                    coloraxis_showscale=False,
                    yaxis_extra=dict(autorange="reversed", title="")
                ))
                fig.update_traces(marker_line_width=0)
                st.plotly_chart(fig, use_container_width=True)

        st.markdown("---")

        c3, c4 = st.columns(2)

        with c3:
            st.markdown("### Продукты с высоким негативом")
            if "product" in posts.columns and "sentiment" in posts.columns:
                neg_df = posts.copy()
                neg_df["sent_cap"] = neg_df["sentiment"].astype(str).str.capitalize()

                product_neg = (
                    neg_df.groupby("product")
                    .agg(
                        total_posts=("product", "count"),
                        negative_posts=("sent_cap", lambda x: (x == "Negative").sum())
                    )
                    .reset_index()
                )
                product_neg = product_neg[product_neg["total_posts"] > 0]
                product_neg["negative_rate"] = (
                    product_neg["negative_posts"] / product_neg["total_posts"] * 100
                ).round(1)
                product_neg = product_neg.sort_values("negative_rate", ascending=False)

                fig = px.bar(
                    product_neg, x="negative_rate", y="product", orientation="h",
                    color="negative_rate",
                    color_continuous_scale=[[0, "rgba(231,76,60,0.25)"], [1, NEG_RED]],
                    hover_data=["total_posts", "negative_posts"]
                )
                fig.update_layout(**PL(
                    height=380, title="Доля негативных постов по продуктам",
                    coloraxis_showscale=False,
                    yaxis_extra=dict(autorange="reversed", title=""),
                    xaxis_extra=dict(title="Негатив, %", ticksuffix="%")
                ))
                fig.update_traces(marker_line_width=0)
                st.plotly_chart(fig, use_container_width=True)

        with c4:
            st.markdown("### Тональность во времени")
            if "date" in posts.columns and "sentiment" in posts.columns:
                df_t = posts.copy()
                df_t["date"] = pd.to_datetime(df_t["date"], errors="coerce")
                df_t = df_t.dropna(subset=["date"])
                df_t["sent_cap"] = df_t["sentiment"].astype(str).str.capitalize()
                df_t["sent_ru"]  = df_t["sent_cap"].map(sentiment_labels).fillna(df_t["sent_cap"])

                ts = (
                    df_t.groupby([pd.Grouper(key="date", freq="W"), "sent_ru"])
                    .size()
                    .reset_index(name="count")
                )

                fig = px.area(
                    ts, x="date", y="count", color="sent_ru",
                    color_discrete_map=SENT_COLORS
                )
                fig.update_layout(**PL(height=380, title="Динамика тональности по неделям"))
                fig.update_traces(line_width=1.5)
                st.plotly_chart(fig, use_container_width=True)

        st.markdown("---")
        st.markdown("### Продукты по времени")

        if "date" in posts.columns and "product" in posts.columns:
            df_p = posts.copy()
            df_p["date"] = pd.to_datetime(df_p["date"], errors="coerce")
            df_p = df_p.dropna(subset=["date"])

            prod_time = (
                df_p.groupby([pd.Grouper(key="date", freq="W"), "product"])
                .size()
                .reset_index(name="count")
            )

            fig = px.line(
                prod_time, x="date", y="count", color="product",
                markers=True, color_discrete_sequence=_COLORWAY
            )
            fig.update_layout(**PL(height=420, title="Какие продукты чаще обсуждали по времени"))
            st.plotly_chart(fig, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 2 · ЖАЛОБЫ
# ═══════════════════════════════════════════════════════════════════════════════
with tab_complaints:
    st.markdown("## Анализ жалоб")

    if "post_type" not in posts.columns:
        st.info("Колонка post_type отсутствует.")
    else:
        complaints_df = posts[posts["post_type"].astype(str) == "Complaint"].copy()

        if complaints_df.empty:
            st.info("Жалоб нет по текущим фильтрам.")
        else:
            c1, c2, c3 = st.columns(3)
            c1.metric("Всего жалоб", len(complaints_df))

            if "product" in complaints_df.columns:
                top_product = complaints_df["product"].value_counts().idxmax()
                c2.metric("Больше всего жалоб", top_product)

            if "sentiment" in complaints_df.columns:
                neg_rate = (
                    complaints_df["sentiment"].astype(str).str.capitalize().eq("Negative").mean() * 100
                )
                c3.metric("Негатив среди жалоб", f"{neg_rate:.1f}%")

            st.markdown("---")

            c4, c5 = st.columns(2)

            with c4:
                st.markdown("### Жалобы по продуктам")
                comp_prod = complaints_df["product"].value_counts().reset_index()
                comp_prod.columns = ["product", "complaints"]

                fig = px.bar(
                    comp_prod, x="complaints", y="product", orientation="h",
                    color="complaints",
                    color_continuous_scale=[[0, "rgba(231,76,60,0.25)"], [1, NEG_RED]]
                )
                fig.update_layout(**PL(
                    height=400, coloraxis_showscale=False,
                    yaxis_extra=dict(autorange="reversed", title="")
                ))
                fig.update_traces(marker_line_width=0)
                st.plotly_chart(fig, use_container_width=True)

            with c5:
                st.markdown("### Тональность жалоб")
                if "sentiment" in complaints_df.columns:
                    comp_sent = complaints_df["sentiment"].astype(str).str.capitalize().value_counts().reset_index()
                    comp_sent.columns = ["sentiment", "count"]
                    comp_sent["sent_ru"] = comp_sent["sentiment"].map(sentiment_labels).fillna(comp_sent["sentiment"])

                    fig = px.pie(
                        comp_sent, names="sent_ru", values="count",
                        hole=0.58, color="sent_ru",
                        color_discrete_map=SENT_COLORS
                    )
                    fig.update_layout(**PL(height=400, legend_extra=dict(orientation="h", y=-0.1)))
                    st.plotly_chart(fig, use_container_width=True)

            st.markdown("---")
            st.markdown("### Частые слова в жалобах")

            text_col = "clean_text" if "clean_text" in complaints_df.columns else "text"
            if text_col in complaints_df.columns:
                all_text = " ".join(complaints_df[text_col].dropna().astype(str)).lower()
                words = re.findall(r"\b[а-яa-z]{4,}\b", all_text)

                stopwords = {
                    "это", "что", "как", "для", "при", "или", "все", "они", "мне", "его", "ваш", "ваши",
                    "свой", "свои", "там", "тут", "уже", "если", "был", "были", "была", "него", "нет",
                    "них", "ним", "бы", "же", "мы", "вы", "оно", "она", "меня", "тебя", "нас", "вас",
                    "freedom", "фридом", "банк", "bank", "kz"
                }
                words = [w for w in words if w not in stopwords]
                freq  = Counter(words).most_common(25)
                wdf   = pd.DataFrame(freq, columns=["word", "count"])

                fig = px.bar(
                    wdf, x="count", y="word", orientation="h",
                    color="count",
                    color_continuous_scale=[[0, "rgba(231,76,60,0.25)"], [1, NEG_RED]]
                )
                fig.update_layout(**PL(
                    height=480, coloraxis_showscale=False,
                    yaxis_extra=dict(autorange="reversed", title="")
                ))
                st.plotly_chart(fig, use_container_width=True)

            render_post_cards(complaints_df, title="Примеры жалоб", page_key="complaints_page", page_size=8)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 3 · СРАВНЕНИЯ
# ═══════════════════════════════════════════════════════════════════════════════
with tab_compare:
    st.markdown("## Анализ сравнений")

    if "post_type" not in posts.columns:
        st.info("Колонка post_type отсутствует.")
    else:
        comparisons_df = posts[posts["post_type"].astype(str) == "Comparison"].copy()

        if comparisons_df.empty:
            st.info("Сравнений нет по текущим фильтрам.")
        else:
            c1, c2, c3 = st.columns(3)
            c1.metric("Всего сравнений", len(comparisons_df))

            if "product" in comparisons_df.columns:
                top_compare_product = comparisons_df["product"].value_counts().idxmax()
                c2.metric("Чаще сравнивают", top_compare_product)

            if "sentiment" in comparisons_df.columns:
                neg_cmp_rate = (
                    comparisons_df["sentiment"].astype(str).str.capitalize().eq("Negative").mean() * 100
                )
                c3.metric("Негатив в сравнениях", f"{neg_cmp_rate:.1f}%")

            st.markdown("---")

            c4, c5 = st.columns(2)

            with c4:
                st.markdown("### Какие продукты чаще сравнивают")
                cmp_prod = comparisons_df["product"].value_counts().reset_index()
                cmp_prod.columns = ["product", "comparisons"]

                fig = px.bar(
                    cmp_prod, x="comparisons", y="product", orientation="h",
                    color="comparisons",
                    color_continuous_scale=[[0, "rgba(26,188,156,0.25)"], [1, TEAL]]
                )
                fig.update_layout(**PL(
                    height=400, coloraxis_showscale=False,
                    yaxis_extra=dict(autorange="reversed", title="")
                ))
                fig.update_traces(marker_line_width=0)
                st.plotly_chart(fig, use_container_width=True)

            with c5:
                st.markdown("### Тональность сравнений")
                if "sentiment" in comparisons_df.columns:
                    cmp_sent = comparisons_df["sentiment"].astype(str).str.capitalize().value_counts().reset_index()
                    cmp_sent.columns = ["sentiment", "count"]
                    cmp_sent["sent_ru"] = cmp_sent["sentiment"].map(sentiment_labels).fillna(cmp_sent["sentiment"])

                    fig = px.pie(
                        cmp_sent, names="sent_ru", values="count",
                        hole=0.58, color="sent_ru",
                        color_discrete_map=SENT_COLORS
                    )
                    fig.update_layout(**PL(height=400, legend_extra=dict(orientation="h", y=-0.1)))
                    st.plotly_chart(fig, use_container_width=True)

            st.markdown("---")
            st.markdown("### Частые слова в сравнениях")

            text_col = "clean_text" if "clean_text" in comparisons_df.columns else "text"
            if text_col in comparisons_df.columns:
                all_text = " ".join(comparisons_df[text_col].dropna().astype(str)).lower()
                words = re.findall(r"\b[а-яa-z]{4,}\b", all_text)

                stopwords = {
                    "это", "что", "как", "для", "при", "или", "все", "они", "мне", "его", "ваш", "ваши",
                    "свой", "свои", "там", "тут", "уже", "если", "был", "были", "была", "него", "нет",
                    "них", "ним", "бы", "же", "мы", "вы", "оно", "она", "меня", "тебя", "нас", "вас",
                    "freedom", "фридом", "банк", "bank", "kz"
                }
                words = [w for w in words if w not in stopwords]
                freq  = Counter(words).most_common(25)
                wdf   = pd.DataFrame(freq, columns=["word", "count"])

                fig = px.bar(
                    wdf, x="count", y="word", orientation="h",
                    color="count",
                    color_continuous_scale=[[0, "rgba(26,188,156,0.25)"], [1, TEAL]]
                )
                fig.update_layout(**PL(
                    height=480, coloraxis_showscale=False,
                    yaxis_extra=dict(autorange="reversed", title="")
                ))
                st.plotly_chart(fig, use_container_width=True)

            render_post_cards(comparisons_df, title="Примеры сравнений", page_key="comparisons_page", page_size=8)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 4 · ИНСАЙТЫ
# ═══════════════════════════════════════════════════════════════════════════════
with tab_insights:
    st.markdown("## Ключевые инсайты")

    if posts.empty:
        st.info("Нет данных.")
    else:
        insights = []

        if "product" in posts.columns and not posts["product"].dropna().empty:
            top_product       = posts["product"].value_counts().idxmax()
            top_product_count = posts["product"].value_counts().max()
            insights.append(f"Самый обсуждаемый продукт: **{top_product}** — {top_product_count} постов.")

        if "post_type" in posts.columns and not posts["post_type"].dropna().empty:
            top_type    = posts["post_type"].value_counts().idxmax()
            top_type_ru = post_type_labels.get(top_type, top_type)
            insights.append(f"Самый частый тип поста: **{top_type_ru}**.")

        if "product" in posts.columns and "sentiment" in posts.columns:
            temp = posts.copy()
            temp["sent_cap"] = temp["sentiment"].astype(str).str.capitalize()

            neg_stats = (
                temp.groupby("product")
                .agg(
                    total=("product", "count"),
                    negative=("sent_cap", lambda x: (x == "Negative").sum())
                )
                .reset_index()
            )
            neg_stats = neg_stats[neg_stats["total"] > 0]
            neg_stats["negative_rate"] = neg_stats["negative"] / neg_stats["total"] * 100
            neg_stats = neg_stats.sort_values("negative_rate", ascending=False)

            if not neg_stats.empty:
                worst_product = neg_stats.iloc[0]["product"]
                worst_rate    = neg_stats.iloc[0]["negative_rate"]
                insights.append(f"Самая высокая доля негатива у продукта **{worst_product}** — {worst_rate:.1f}%.")

        if "post_type" in posts.columns:
            comp_count = (posts["post_type"].astype(str) == "Complaint").sum()
            cmp_count  = (posts["post_type"].astype(str) == "Comparison").sum()
            insights.append(f"Жалобы показывают проблемные точки продукта: найдено **{comp_count}** жалоб.")
            insights.append(f"Сравнения показывают конкуренцию и выбор пользователей: найдено **{cmp_count}** сравнений.")

        if "relevance_type" in posts.columns:
            rel = posts["relevance_type"].value_counts()
            if "comments_only" in rel.index:
                insights.append(
                    f"Есть **{rel['comments_only']}** постов, где Freedom упоминается только в комментариях. "
                    f"Это важно: обсуждение бренда может появляться не в самом посте, а внутри реакции людей."
                )

        for i, text in enumerate(insights, start=1):
            st.markdown(f"""
            <div class="insight-card">
                <b>Инсайт {i}:</b> {text}
            </div>
            """, unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("### Где упоминается Freedom")

        if "relevance_type" in posts.columns:
            rt = posts["relevance_type"].value_counts().reset_index()
            rt.columns = ["type", "count"]
            rt["type_ru"] = rt["type"].map(relevance_labels).fillna(rt["type"])

            fig = px.treemap(
                rt, path=["type_ru"], values="count",
                color="count",
                color_continuous_scale=[[0, "rgba(26,188,156,0.33)"], [0.5, GREEN], [1, DARK_GREEN]]
            )
            fig.update_layout(**PL(height=360, coloraxis_showscale=False))
            st.plotly_chart(fig, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 5 · ДАННЫЕ
# ═══════════════════════════════════════════════════════════════════════════════
with tab_raw:
    st.markdown("## Примеры постов")
    st.markdown("Реальные примеры постов из Threads")

    ds_choice = st.radio("Датасет", ["Посты", "Комментарии"], horizontal=True)
    df_show   = posts if ds_choice == "Посты" else comments

    if df_show.empty:
        st.warning("Нет данных для отображения.")
    else:
        view_mode = st.radio("View", ["Card View", "Table View"], horizontal=True)
        search    = st.text_input("🔍 Поиск по тексту", "")

        if search and "text" in df_show.columns:
            df_show = df_show[df_show["text"].astype(str).str.contains(search, case=False, na=False)]

        if view_mode == "Card View":
            limit = st.slider("Количество карточек", 5, 50, 10)

            for _, row in df_show.head(limit).iterrows():
                username = row.get("username", "unknown")
                if pd.isna(username):
                    username = "unknown"
                if not str(username).startswith("@"):
                    username = "@" + str(username)

                text      = html.escape(str(row.get("text", "")))
                product   = html.escape(str(row.get("product", "Other")))
                post_type = str(row.get("post_type", "Unknown"))
                sentiment = str(row.get("sentiment", "Neutral"))
                url       = html.escape(str(row.get("url", "#")))
                relevance = str(row.get("relevance_type", "unknown"))

                date = row.get("date", "")
                if pd.notna(date):
                    try:
                        date = pd.to_datetime(date).strftime("%Y-%m-%d")
                    except Exception:
                        date = str(date)
                else:
                    date = ""

                like_count  = int(row.get("like_count",  0)) if pd.notna(row.get("like_count",  0)) else 0
                reply_count = int(row.get("reply_count", 0)) if pd.notna(row.get("reply_count", 0)) else 0
                image_count = int(row.get("image_count", 0)) if pd.notna(row.get("image_count", 0)) else 0

                post_type_ru   = html.escape(post_type_labels.get(post_type, post_type))
                sent_badge     = _badge_sentiment_html(sentiment)
                relevance_disp = _relevance_html(relevance)

                st.markdown(f"""
<div class="post-card">
    <div class="post-header">
        <div class="badge-row">
            <span class="post-user">{html.escape(str(username))}</span>
            {sent_badge}
            <span class="badge badge-type">{post_type_ru}</span>
            <span class="badge badge-product">{product}</span>
        </div>
        <div>
            <span class="post-date">{date}</span>
            <a class="post-link" href="{url}" target="_blank">🔗 View on Threads</a>
        </div>
    </div>
    <div class="post-text">{text}</div>
    <div class="post-footer">
        <div class="post-metrics">
            <span>💗 {like_count} likes</span>
            <span>💬 {reply_count} replies</span>
            <span>🖼️ {image_count} images</span>
        </div>
        <div>{relevance_disp}</div>
    </div>
</div>
""", unsafe_allow_html=True)

        else:
            st.markdown("### Таблица")
            all_cols = [c for c in df_show.columns.tolist() if c != "engagement"]

            default_cols = [
                c for c in [
                    "post_index", "threads_id", "date", "username",
                    "product", "sentiment", "post_type", "relevance_type", "text", "url"
                ]
                if c in all_cols
            ]
            if not default_cols:
                default_cols = all_cols[:8]

            sel_cols = st.multiselect("Колонки", all_cols, default=default_cols)
            show_df  = df_show[sel_cols] if sel_cols else df_show[all_cols]

            st.dataframe(show_df.reset_index(drop=True), use_container_width=True, height=500)

            csv_bytes = df_show[all_cols].to_csv(index=False).encode("utf-8")
            st.download_button(
                "⬇️ Скачать CSV",
                data=csv_bytes,
                file_name=f"freedom_{ds_choice.lower()}_filtered.csv",
                mime="text/csv"
            )

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div style="text-align:center;margin-top:40px;padding:20px;
     color:{TEXT_MUTED};font-family:'JetBrains Mono';font-size:0.7rem;
     border-top:1px solid {TEAL}33;">
  Freedom Ecosystem Analytics Platform · Threads Social Intelligence · 2024
</div>
""", unsafe_allow_html=True)