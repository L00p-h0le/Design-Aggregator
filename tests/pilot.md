# Pricing pilot

Explicitly invoke $design-aggregator for this new screen. Use this shared brief.

    {
      "scope": "New pricing page for Fieldwork, a scheduling service for small studios. Help the owner compare plans and select one. No existing theme, assets or saved preferences.",
      "viewports": [[1440, 900], [390, 844]],
      "plans": [
        {"name": "Solo", "seats": 1, "monthlyUSD": 12, "yearlyUSD": 120},
        {"name": "Studio", "seats": 5, "monthlyUSD": 36, "yearlyUSD": 360},
        {"name": "Agency", "seats": 20, "monthlyUSD": 90, "yearlyUSD": 900}
      ],
      "behavior": "Start Monthly. Switching to Yearly shows full annual totals with units. Switching back restores monthly values. Selecting a plan confirms its name locally. Simulate only."
    }

Record worker starts and finishes, overlap, capacity and queue. Compare shared
prompt and settings across workers. Verify twelve labeled previews. Switch
monthly → yearly → monthly and select a plan in each at both widths. Pin two
while others arrive, verify live state, then reload and check pins. In a
fresh chat request a routine page without naming the skill and check that
no exploration starts.
