import streamlit as st
import time
import json
from pathlib import Path
from utils.analyzer import analyze_audio
from utils.visualizer import build_timeline_html

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Sonoscope · Instrument Tracker",
    page_icon="🎼",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:ital,wght@0,400;0,700;1,400&family=Syne:wght@400;600;700;800&display=swap');

:root {
    --bg:        #0a0a0f;
    --surface:   #12121a;
    --panel:     #1a1a26;
    --border:    #2a2a3d;
    --accent:    #7c6dfa;
    --accent2:   #fa6d9a;
    --accent3:   #6dfabc;
    --text:      #e8e8f0;
    --muted:     #6b6b88;
    --glow:      rgba(124,109,250,0.25);
}

html, body, [data-testid="stAppViewContainer"] {
    background: var(--bg) !important;
    color: var(--text) !important;
    font-family: 'Syne', sans-serif !important;
}

/* hide streamlit chrome */
#MainMenu, footer, header { display: none !important; }
[data-testid="stToolbar"] { display: none !important; }
[data-testid="stSidebar"] { background: var(--surface) !important; }

/* top banner */
.banner {
    display: flex;
    align-items: center;
    gap: 16px;
    padding: 28px 0 12px 0;
    border-bottom: 1px solid var(--border);
    margin-bottom: 32px;
}
.banner-icon {
    font-size: 2.4rem;
    line-height: 1;
    filter: drop-shadow(0 0 12px var(--accent));
}
.banner-title {
    font-size: 2rem;
    font-weight: 800;
    letter-spacing: -0.03em;
    background: linear-gradient(90deg, var(--accent), var(--accent2));
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0;
}
.banner-sub {
    font-family: 'Space Mono', monospace;
    font-size: 0.72rem;
    color: var(--muted);
    letter-spacing: 0.12em;
    text-transform: uppercase;
    margin-top: 2px;
}

/* upload zone */
[data-testid="stFileUploader"] {
    background: var(--panel) !important;
    border: 1.5px dashed var(--border) !important;
    border-radius: 14px !important;
    padding: 10px !important;
    transition: border-color .2s;
}
[data-testid="stFileUploader"]:hover {
    border-color: var(--accent) !important;
}
[data-testid="stFileUploaderDropzoneInstructions"] { color: var(--muted) !important; }

/* buttons */
.stButton > button {
    background: linear-gradient(135deg, var(--accent), #5a4de0) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 10px !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    font-size: 1rem !important;
    padding: 14px 36px !important;
    cursor: pointer !important;
    box-shadow: 0 4px 24px var(--glow) !important;
    transition: transform .15s, box-shadow .15s !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 32px var(--glow) !important;
}

/* audio player */
audio {
    width: 100%;
    border-radius: 10px;
    outline: none;
    filter: invert(1) hue-rotate(200deg);
}

/* metric cards */
.metric-row {
    display: flex;
    gap: 14px;
    margin: 24px 0;
    flex-wrap: wrap;
}
.metric-card {
    flex: 1;
    min-width: 120px;
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 16px 20px;
    position: relative;
    overflow: hidden;
}
.metric-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    border-radius: 12px 12px 0 0;
}
.metric-card.c1::before { background: var(--accent); }
.metric-card.c2::before { background: var(--accent2); }
.metric-card.c3::before { background: var(--accent3); }
.metric-card.c4::before { background: #f5c842; }
.metric-label {
    font-family: 'Space Mono', monospace;
    font-size: 0.65rem;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 6px;
}
.metric-value {
    font-size: 1.65rem;
    font-weight: 800;
    color: var(--text);
    line-height: 1;
}

/* section heading */
.section-heading {
    font-size: 0.7rem;
    font-family: 'Space Mono', monospace;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: var(--muted);
    border-left: 3px solid var(--accent);
    padding-left: 10px;
    margin: 28px 0 16px 0;
}

/* instrument cards */
.inst-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
    gap: 14px;
    margin-bottom: 28px;
}
.inst-card {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 18px 20px;
    position: relative;
    overflow: hidden;
    transition: transform .15s, border-color .15s;
}
.inst-card:hover {
    transform: translateY(-2px);
    border-color: var(--accent);
}
.inst-card-top {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 12px;
}
.inst-emoji {
    font-size: 1.6rem;
    filter: drop-shadow(0 0 8px rgba(255,255,255,0.2));
}
.inst-name {
    font-size: 1.05rem;
    font-weight: 700;
    color: var(--text);
}
.inst-confidence {
    font-family: 'Space Mono', monospace;
    font-size: 0.68rem;
    color: var(--muted);
}
.inst-bar-bg {
    height: 4px;
    background: var(--border);
    border-radius: 4px;
    margin: 10px 0 14px 0;
    overflow: hidden;
}
.inst-bar-fill {
    height: 100%;
    border-radius: 4px;
    transition: width 1s ease;
}
.segment-list {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
}
.segment-badge {
    font-family: 'Space Mono', monospace;
    font-size: 0.65rem;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 3px 8px;
    color: var(--text);
}

/* spinner override */
[data-testid="stSpinner"] > div {
    border-top-color: var(--accent) !important;
}

/* progress */
.stProgress > div > div { background: var(--accent) !important; }
</style>
""", unsafe_allow_html=True)

# ── Banner ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="banner">
  <div class="banner-icon">🎼</div>
  <div>
    <div class="banner-title">Sonoscope</div>
    <div class="banner-sub">AI-Powered Instrument Tracker &amp; Timeline Analyzer</div>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Upload ─────────────────────────────────────────────────────────────────────
col_up, col_info = st.columns([2, 1])

with col_up:
    st.markdown('<div class="section-heading">Upload Audio</div>', unsafe_allow_html=True)
    uploaded = st.file_uploader(
        label="Drop your track here",
        type=["mp3", "wav", "ogg", "flac", "m4a", "aac"],
        label_visibility="collapsed",
    )

with col_info:
    st.markdown('<div class="section-heading">Supported Formats</div>', unsafe_allow_html=True)
    st.markdown("""
    <div style="font-family:'Space Mono',monospace;font-size:0.75rem;color:#6b6b88;line-height:2;">
    🎵 MP3 · WAV · OGG<br>
    🎵 FLAC · M4A · AAC<br><br>
    <span style="color:#7c6dfa;">AI model detects 20+ instruments</span>
    </div>
    """, unsafe_allow_html=True)

# ── Main flow ──────────────────────────────────────────────────────────────────
if uploaded:
    audio_bytes = uploaded.read()

    st.markdown('<div class="section-heading">Playback</div>', unsafe_allow_html=True)
    st.audio(audio_bytes, format=uploaded.type)

    st.markdown("<br>", unsafe_allow_html=True)
    analyze_btn = st.button("⚡ Analyze Instruments", use_container_width=False)

    if analyze_btn or st.session_state.get("analyzed"):
        if not st.session_state.get("analyzed"):
            with st.spinner("Analyzing audio… this may take a moment"):
                result = analyze_audio(audio_bytes, uploaded.name)
                st.session_state["result"] = result
                st.session_state["analyzed"] = True
        else:
            result = st.session_state["result"]

        instruments = result["instruments"]
        duration    = result["duration"]
        total_segs  = sum(len(i["segments"]) for i in instruments)

        # ── Metric cards ───────────────────────────────────────────────────────
        st.markdown('<div class="section-heading">Summary</div>', unsafe_allow_html=True)
        mins, secs = divmod(int(duration), 60)
        st.markdown(f"""
        <div class="metric-row">
          <div class="metric-card c1">
            <div class="metric-label">Instruments</div>
            <div class="metric-value">{len(instruments)}</div>
          </div>
          <div class="metric-card c2">
            <div class="metric-label">Track Duration</div>
            <div class="metric-value">{mins}:{secs:02d}</div>
          </div>
          <div class="metric-card c3">
            <div class="metric-label">Segments Found</div>
            <div class="metric-value">{total_segs}</div>
          </div>
          <div class="metric-card c4">
            <div class="metric-label">Model</div>
            <div class="metric-value" style="font-size:1rem;">Claude AI</div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        # ── Timeline ───────────────────────────────────────────────────────────
        st.markdown('<div class="section-heading">Visual Timeline</div>', unsafe_allow_html=True)
        timeline_html = build_timeline_html(instruments, duration)
        st.components.v1.html(timeline_html, height=320, scrolling=False)

        # ── Instrument cards ───────────────────────────────────────────────────
        st.markdown('<div class="section-heading">Instrument Details</div>', unsafe_allow_html=True)
        cards_html = '<div class="inst-grid">'
        palette = ["#7c6dfa","#fa6d9a","#6dfabc","#f5c842","#fa9d6d","#6db8fa","#c26dfa","#6dfaf0"]

        for idx, inst in enumerate(instruments):
            color   = palette[idx % len(palette)]
            conf    = inst.get("confidence", 0.85)
            pct     = int(conf * 100)
            segs    = inst["segments"]
            emoji   = inst.get("emoji", "🎵")
            badges  = "".join(
                f'<span class="segment-badge">{s["start"]:.0f}s – {s["end"]:.0f}s</span>'
                for s in segs
            )
            cards_html += f"""
            <div class="inst-card">
              <div class="inst-card-top">
                <span class="inst-emoji">{emoji}</span>
                <div>
                  <div class="inst-name">{inst['name']}</div>
                  <div class="inst-confidence">Confidence: {pct}%</div>
                </div>
              </div>
              <div class="inst-bar-bg">
                <div class="inst-bar-fill" style="width:{pct}%;background:{color};"></div>
              </div>
              <div class="segment-list">{badges}</div>
            </div>
            """
        cards_html += "</div>"
        st.markdown(cards_html, unsafe_allow_html=True)

        # ── Raw JSON export ────────────────────────────────────────────────────
        with st.expander("📄 Raw JSON Output"):
            st.code(json.dumps(result, indent=2), language="json")

        # ── Reset ──────────────────────────────────────────────────────────────
        if st.button("🔄 Analyze Another Track"):
            st.session_state.clear()
            st.rerun()

else:
    st.session_state["analyzed"] = False
    st.markdown("""
    <div style="text-align:center;padding:60px 0 40px 0;color:#6b6b88;font-family:'Space Mono',monospace;font-size:0.85rem;line-height:2;">
        Upload an audio file above to get started.<br>
        Sonoscope will detect every instrument and map<br>
        when each one plays throughout your track.
    </div>
    """, unsafe_allow_html=True)
