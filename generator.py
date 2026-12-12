"""AI Advertisement Copy Generator (template-based NLP). Task AI-CM-004."""
import json
import random
import re
from collections import Counter

from nltk.stem import PorterStemmer
from nltk.tokenize import wordpunct_tokenize  # needs no corpus download

PLATFORMS = {  # limits as given in the task brief
    "google_ads":    {"headline": 30, "description": 90,  "n_head": 3, "n_desc": 2},
    "facebook_ads":  {"headline": 40, "description": 125, "n_head": 1, "n_desc": 1},
    "instagram_ads": {"headline": 40, "description": 125, "n_head": 1, "n_desc": 1},
    "linkedin_ads":  {"headline": 70, "description": 100, "n_head": 1, "n_desc": 1},
    "display_ads":   {"headline": 30, "description": 90,  "n_head": 1, "n_desc": 1},
}
HEADLINES = [
    "{product}", "Get {benefit}", "Want {benefit}?", "Discover {product}",
    "{benefit} Starts Here", "Try {product} Today", "Tired of {problem}?",
    "Unlock {benefit} with {product}", "{keyword} Made Simple",
    "Boost Your {keyword} Skills", "{product}: Built for {benefit}",
]
BODIES = [
    "Struggling with {problem}? {product} helps you get {benefit}.",
    "{product} is built for {benefit}. See how it works.",
    "Want {benefit}? Start with {product} today.",
    "Learn {keyword} with {product} and work toward {benefit}.",
    "{product}: a simple way to move toward {benefit}.",
    "Explore {product} for {keyword}.",
]
OFFER_BODY = "Get {discount}% off {product}. Aim for {benefit}."
CTAS = ["Get Started", "Sign Up Now", "Learn More", "Explore", "See How It Works"]
TRIGGERS = {
    "fear": ["don't miss", "limited", "last chance", "expires"],
    "greed": ["free", "save", "off", "bonus", "exclusive"],
    "trust": ["guaranteed", "certified", "trusted", "proven"],
    "curiosity": ["secret", "discover", "revealed", "surprising"],
    "urgency": ["now", "today", "hurry", "quick"],
    "belonging": ["join", "community", "together", "everyone"],
}
POWER_WORDS = ["free", "new", "proven", "instant", "exclusive", "premium",
               "essential", "powerful", "simple", "unlock", "boost"]
STOPWORDS = set("a an the and or of to for in on with is are be your you our we this "
                "that it its as at by from will can how get has have".split())
stemmer = PorterStemmer()


def tokens(text):
    return [t.lower() for t in wordpunct_tokenize(text) if t.isalpha()]


def has_phrase(text, phrase):
    """Whole-word match, so 'now' does not match 'know'."""
    return re.search(rf"\b{re.escape(phrase)}\b", text.lower()) is not None


def extract_keywords(text, top=5):
    words = [w for w in tokens(text) if w not in STOPWORDS and len(w) > 2]
    counts = Counter(stemmer.stem(w) for w in words)
    first = {}
    for w in words:
        first.setdefault(stemmer.stem(w), w)
    return [first[s] for s, _ in counts.most_common(top)]


def triggers_in(text):
    found = {k: [w for w in v if has_phrase(text, w)] for k, v in TRIGGERS.items()}
    return {k: v for k, v in found.items() if v}


def ctr_score(text):
    """Heuristic 0-95 score for comparing variants. Not a measured CTR."""
    score = 50 + 5 * sum(has_phrase(text, w) for w in POWER_WORDS)
    score += 3 * sum(len(v) for v in triggers_in(text).values())
    score += 5 * bool(re.search(r"\d", text)) + 5 * ("?" in text)
    n = len(tokens(text))
    score += 10 if 10 <= n <= 30 else (-5 if n > 50 else 0)
    return max(0, min(score, 95))


def suggestions(text, keywords):
    tips = []
    if not triggers_in(text):
        tips.append("Add an emotional trigger such as 'today' or 'join'.")
    if not re.search(r"\d", text):
        tips.append("Add a real number (price, duration, discount).")
    if "?" not in text:
        tips.append("Test a variant with a question headline.")
    if keywords and not any(has_phrase(text, k) for k in keywords):
        tips.append(f"Include a keyword such as '{keywords[0]}'.")
    return tips


def analyze_competitor(copy):
    return {"keywords": extract_keywords(copy), "triggers": triggers_in(copy),
            "score": ctr_score(copy)}


def _pick(templates, values, limit, n, rng, keyword_first=False):
    """Fill templates and keep only those that fit, so nothing is cut mid-phrase."""
    filled = []
    for t in templates:
        text = t.format(**values)
        if len(text) <= limit and text not in filled:
            filled.append(text)
    rng.shuffle(filled)
    if keyword_first:
        filled.sort(key=lambda s: not has_phrase(s, values["keyword"]))
    while len(filled) < n:  # very long inputs: shorten at a word boundary
        cut = values["product"][:limit + 1].rsplit(" ", 1)[0][:limit]
        filled.append(cut)
    return filled[:n]


def generate_ad(product, platform="google_ads", benefit="Career Growth",
                problem="Slow Progress", keywords="", discount="", seed=None):
    product = " ".join(product.split())
    if not product:
        raise ValueError("Product name is required.")
    if platform not in PLATFORMS:
        raise ValueError(f"Unknown platform: {platform}")
    cfg, rng = PLATFORMS[platform], random.Random(seed)
    kws = extract_keywords(keywords or product)
    values = {"product": product, "benefit": benefit or "Career Growth",
              "problem": problem or "Slow Progress", "discount": discount,
              "keyword": (kws[0] if kws else product).title()}
    heads = _pick(HEADLINES, values, cfg["headline"], cfg["n_head"], rng, bool(keywords))
    bodies = BODIES[:]
    if discount:  # only mention a discount the user actually supplied
        bodies.append(OFFER_BODY)
    descs = _pick(bodies, values, cfg["description"], cfg["n_desc"], rng, bool(keywords))
    cta = rng.choice(CTAS)
    full = " ".join(heads + descs + [cta])
    return {"platform": platform, "headlines": heads, "descriptions": descs, "cta": cta,
            "keywords": kws, "score": ctr_score(full), "triggers": triggers_in(full),
            "suggestions": suggestions(full, kws)}


def ab_variants(product, platform="google_ads", count=3, **kw):
    ads = [generate_ad(product, platform, seed=i, **kw) for i in range(count)]
    return sorted(ads, key=lambda a: a["score"], reverse=True)


def save_json(ads, path="generated_ads.json"):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(ads, f, indent=2)
