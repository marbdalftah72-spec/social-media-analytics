# Metrics definitions

- **Engagement** = likes + shares + comments.
- **Engagement rate** (per post) = engagement / views, falling back to
  engagement / author followers when views are unknown (0). The overall
  rate uses summed engagement over summed reach.
- **Virality score** (0–100) = min(100, (likes + 2·comments + 3·shares) /
  reach × 100). Shares weigh most because they redistribute content.
- **Engagement mix** = each component's share of total engagement.
- **Sentiment score** ∈ [-1, 1]: lexicon words score ±1 (×1.5 after an
  intensifier such as "very"; sign-flipped after a negator such as "not"
  within the previous two tokens), averaged over matched words.
  Labels: > 0.15 positive, < -0.15 negative, otherwise neutral.
  **Net sentiment** = (positive − negative) / total posts.
- **Share of voice** = a brand's mention count / all tracked brands'
  mention counts. A mention is the brand string in text, hashtags,
  mentions, or as the author handle.
- **Anomaly** = a post whose engagement z-score (population standard
  deviation) has absolute value ≥ threshold (default 2.0, configurable).
- **Reach estimate** = sum of each unique author's maximum follower
  count (an upper bound), plus total views and view-through rate.
- **Influencer efficiency** = total engagement / followers; the ranking
  score blends reach (√followers) with efficiency so neither tiny nor
  huge accounts dominate purely on one axis.
- **Follower tiers**: emerging < 1k, nano 1k–10k, micro 10k–100k,
  macro 100k–1M, mega ≥ 1M.
- **Growth (7d)** = engagement in the last 7 days vs the preceding
  7 days, as a percentage change (100% when the prior period is zero
  and the recent period is not).
- **Campaign goal progress** = matched engagement / goal engagement.
