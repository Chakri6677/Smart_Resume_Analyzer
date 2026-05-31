#!/bin/bash
# Smart Resume AI v3 — Setup & Run Script

echo "🧠 Smart Resume AI v3 Setup"
echo "================================"

# Install dependencies
echo "📦 Installing Python packages..."
pip install -r requirements.txt

# Download spacy model
echo "🔤 Downloading spaCy English model..."
python -m spacy download en_core_web_sm

# Download NLTK data
echo "📚 Downloading NLTK data..."
python -c "import nltk; nltk.download('stopwords'); nltk.download('punkt')"

echo ""
echo "✅ Setup complete!"
echo ""
echo "🚀 Run the app with:"
echo "   streamlit run app.py"
echo ""
echo "Features in v3:"
echo "  ✓ ML-based semantic skill matching"
echo "  ✓ Dataset-driven role profiles (no hardcoded keywords)"
echo "  ✓ TF-IDF + semantic cosine similarity scoring"
echo "  ✓ Resume Builder with HTML preview + PDF export"
echo "  ✓ Fully working Dashboard with suggestions & history"
echo "  ✓ Score Booster with live ranked improvements"
echo "  ✓ Works without job description (graceful fallback)"
