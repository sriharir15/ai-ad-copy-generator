# Project Report: AI Advertisement Copy Generator (AI-CM-004)

## Objective
Generate platform-specific ad copy with variants for A/B testing.

## Flow
Input -> keyword extraction -> template filling -> length filter -> scoring and suggestions.

## Modules
- generator.py: platform limits, templates, NLP, scoring, competitor analysis
- app.py and templates/index.html: web interface
- main.py: command line run, pandas summary, export
- tests/: character limits, trigger matching, input validation

## Scoring
Base 50, +5 per power word, +3 per trigger word, +5 for a number, +5 for a question,
+10 for 10-30 words (-5 above 50), capped at 95.

## Design choices
Templates that exceed a limit are skipped rather than cut mid-sentence.
No invented customer counts, reviews or discounts are added to ads.

## Limitations and future work
Add an LLM for more varied copy and train the CTR model on real campaign data.
