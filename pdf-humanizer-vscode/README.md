# 📝 PDF Humanizer - Rephrasy API Integration

A VSCode project that reads PDF files, detects AI-generated content, humanizes the text using Rephrasy's API, and outputs a clean new PDF.

## 🚀 Quick Setup

### 1. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Your API Key
Edit the `.env` file:
```
REPHRASY_API_KEY=your_api_key_here
```

### 3. Place Your PDF
Copy your PDF into the project folder (or provide a path).

### 4. Run It!

**Full Pipeline** (Detect → Humanize → Generate PDF):
```bash
python src/main.py --input your_paper.pdf
```

**Detection Only** (just check AI score):
```bash
python src/main.py --input your_paper.pdf --detect-only
```

**Custom Options**:
```bash
python src/main.py --input paper.pdf --model v3 --style creative --chunk-size 300
```

## 📋 Command Line Options

| Option | Default | Description |
|--------|---------|-------------|
| `--input`, `-i` | (required) | Path to input PDF |
| `--output`, `-o` | `output/humanized_<name>.pdf` | Output PDF path |
| `--detect-only`, `-d` | false | Only run AI detection |
| `--model`, `-m` | `v3` | Humanizer model: `v3`, `Undetectable Model v2`, `Undetectable Model`, `SEO Model` |
| `--style`, `-s` | `professional` | Writing style (v3 only): `creative`, `journalistic`, `professional` |
| `--chunk-size`, `-c` | 500 | Max words per API chunk |

## 📁 Project Structure
```
pdf-humanizer-vscode/
├── .env                  ← Your API key (DO NOT share!)
├── .gitignore            ← Keeps .env and output out of git
├── .vscode/
│   ├── settings.json     ← Python config
│   └── launch.json       ← Debug configurations
├── requirements.txt      ← Python dependencies
├── README.md             ← This file
├── src/
│   ├── __init__.py
│   ├── main.py           ← Main entry point
│   ├── pdf_reader.py     ← PDF text extraction
│   ├── rephrasy_api.py   ← Rephrasy API client
│   └── pdf_writer.py     ← PDF generation
└── output/               ← Generated files go here
```

## 🔍 How It Works

1. **Extract** - Reads your PDF and pulls out all text
2. **Detect** - Sends text to Rephrasy's AI Detector (sentence-level)
3. **Humanize** - Sends chunks to Rephrasy's Humanizer API
4. **Re-scan** - Checks the humanized text to verify it passes
5. **Export** - Creates a clean PDF + raw text file

## ⚙️ VSCode Usage

Open the project folder in VSCode. Two debug configurations are pre-set:
- **Run Humanizer** - Full pipeline on `input.pdf`
- **Run Detector Only** - Just scan `input.pdf`

Press `F5` to run either config.

## 💡 Tips

- Start with `--detect-only` to see how your paper scores
- Use `--style creative` for more natural-sounding output
- Smaller `--chunk-size` (300) can give better results on dense text
- The `output/` folder has both `.pdf` and `.txt` files
