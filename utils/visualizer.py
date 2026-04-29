"""
utils/visualizer.py
Builds a self-contained HTML timeline visualization.
"""

COLORS = [
    "#7c6dfa", "#fa6d9a", "#6dfabc", "#f5c842",
    "#fa9d6d", "#6db8fa", "#c26dfa", "#6dfaf0",
    "#fa6d6d", "#b8fa6d",
]


def fmt_time(secs: float) -> str:
    m, s = divmod(int(secs), 60)
    return f"{m}:{s:02d}"


def build_timeline_html(instruments: list, duration: float) -> str:
    """Return a standalone HTML snippet with an SVG-based timeline."""

    if not instruments or duration <= 0:
        return "<p style='color:#6b6b88;font-family:monospace;'>No data.</p>"

    row_h   = 36        # px per instrument row
    label_w = 160       # px for label column
    padding = 20        # vertical padding top+bottom
    tick_h  = 24        # px for time axis at top
    chart_w = 700       # inner chart width (will be 100% via viewBox)

    total_h = tick_h + padding + len(instruments) * row_h + padding

    # Build SVG rows
    rows_svg = ""
    for i, inst in enumerate(instruments):
        color = COLORS[i % len(COLORS)]
        y_center = tick_h + padding + i * row_h + row_h / 2

        # alternating row bg
        if i % 2 == 0:
            rows_svg += f'<rect x="{label_w}" y="{tick_h + padding + i * row_h}" width="{chart_w - label_w}" height="{row_h}" fill="rgba(255,255,255,0.02)"/>'

        # label
        emoji = inst.get("emoji", "🎵")
        name  = inst.get("name", "Unknown")
        short = name[:20] + ("…" if len(name) > 20 else "")
        rows_svg += f'''
        <text x="{label_w - 10}" y="{y_center + 5}" 
              text-anchor="end" fill="#9090b0"
              font-family="Space Mono, monospace" font-size="11">
          {emoji} {short}
        </text>'''

        # segments
        for seg in inst.get("segments", []):
            s = float(seg["start"])
            e = float(seg["end"])
            x1 = label_w + (s / duration) * (chart_w - label_w)
            x2 = label_w + (e / duration) * (chart_w - label_w)
            w  = max(x2 - x1, 3)
            tip = f"{s:.1f}s – {e:.1f}s"
            rows_svg += f'''
            <rect x="{x1:.1f}" y="{y_center - 10}" width="{w:.1f}" height="20"
                  rx="4" fill="{color}" opacity="0.85">
              <title>{name}: {tip}</title>
            </rect>'''

    # Time ticks
    ticks_svg = ""
    n_ticks = 10
    for t in range(n_ticks + 1):
        secs = (t / n_ticks) * duration
        x    = label_w + (secs / duration) * (chart_w - label_w)
        ticks_svg += f'''
        <line x1="{x:.1f}" y1="{tick_h}" x2="{x:.1f}" y2="{total_h - padding}"
              stroke="rgba(255,255,255,0.06)" stroke-width="1"/>
        <text x="{x:.1f}" y="{tick_h - 6}" text-anchor="middle"
              fill="#5a5a78" font-family="Space Mono, monospace" font-size="10">
          {fmt_time(secs)}
        </text>'''

    svg = f'''
    <svg viewBox="0 0 {chart_w} {total_h}" xmlns="http://www.w3.org/2000/svg"
         style="width:100%;background:#12121a;border-radius:14px;border:1px solid #2a2a3d;">
      {ticks_svg}
      {rows_svg}
    </svg>'''

    return svg
