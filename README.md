# 🎼 Sonoscope — AI Instrument Tracker

Upload any song and Sonoscope will detect every instrument and show you **exactly when each one plays** across a visual timeline — powered by Claude AI.

---

## ✨ Features

- **AI-Powered Analysis** — Claude listens to your audio and identifies 20+ instruments
- **Visual Timeline** — SVG timeline showing each instrument's segments at a glance
- **Instrument Cards** — Confidence scores, emojis, and per-segment timestamps
- **JSON Export** — Download raw analysis data for further processing
- **Supports**: MP3 · WAV · OGG · FLAC · M4A · AAC

---

## 🚀 Quick Start

### 1. Clone the repo
```bash
git clone https://github.com/your-username/sonoscope.git
cd sonoscope
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Set your Anthropic API key
```bash
export ANTHROPIC_API_KEY=sk-ant-...
```
Or create a `.env` file:
```
ANTHROPIC_API_KEY=sk-ant-...
```

### 4. Run the app
```bash
streamlit run app.py
```

Then open [http://localhost:8501](http://localhost:8501) in your browser.

---

## 📁 Project Structure

```
sonoscope/
├── app.py               # Main Streamlit application
├── requirements.txt     # Python dependencies
├── README.md
└── utils/
    ├── __init__.py
    ├── analyzer.py      # Claude API audio analysis
    └── visualizer.py    # SVG timeline builder
```

---

## 🔑 API Key

This app uses the [Anthropic API](https://console.anthropic.com/). You'll need an account and API key.

Set it as an environment variable:
```bash
export ANTHROPIC_API_KEY=your_key_here
```

Or in Streamlit Cloud, add it under **Settings → Secrets**:
```toml
ANTHROPIC_API_KEY = "your_key_here"
```

---

## 🎛️ How it Works

1. You upload an audio file
2. The audio is base64-encoded and sent to Claude
3. Claude analyzes the track and returns a JSON list of instruments + timestamps
4. The app renders a visual timeline and instrument cards

---

## 📦 Deploying to Streamlit Cloud

1. Push to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your repo → set `app.py` as the main file
4. Add `ANTHROPIC_API_KEY` in Secrets
5. Deploy!

---

## 🛠️ Customization

- **Add more instruments** to the `EMOJI_MAP` in `utils/analyzer.py`
- **Change colors** in `utils/visualizer.py` (`COLORS` list)
- **Adjust the prompt** in `utils/analyzer.py` to tune detection behavior

---

## License

MIT
