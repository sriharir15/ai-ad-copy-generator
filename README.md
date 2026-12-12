# AI Advertisement Copy Generator (AI-CM-004)

Generates headlines, body copy and CTAs for Google, Facebook, Instagram, LinkedIn and Display ads.

## Features
- Platform character limits, keyword integration
- Three A/B variants, ranked by score
- Emotional trigger analysis, suggestions, competitor copy analysis
- Flask web interface and command line, JSON/CSV export

## Setup
    python -m venv venv
    venv\Scripts\activate        (macOS/Linux: source venv/bin/activate)
    pip install -r requirements.txt

## Run
    python app.py                 then open http://127.0.0.1:5000
    python main.py                command line version
    python -m unittest discover -s tests

## Limitations
Copy comes from templates plus NLTK tokenizing and stemming, not a large language model.
The score is a rule-based heuristic, not a CTR measured from real ad data.
