import pandas as pd
from generator import PLATFORMS, ab_variants, save_json

product = input("Product name: ").strip() or "AI Internship Program"
benefit = input("Main benefit: ").strip() or "Career Growth"

ads = []
for platform in PLATFORMS:
    ads += ab_variants(product, platform, benefit=benefit)

df = pd.DataFrame(ads)
for _, ad in df.iterrows():
    print(f"\n[{ad.platform}] score {ad.score}/95")
    print("  Headlines:   ", " | ".join(ad.headlines))
    print("  Descriptions:", " | ".join(ad.descriptions))
    print("  CTA:         ", ad.cta)

print("\nAverage score by platform:")
print(df.groupby("platform")["score"].mean().round(1).to_string())
save_json(ads)
df.to_csv("generated_ads.csv", index=False)
print("\nSaved generated_ads.json and generated_ads.csv")
