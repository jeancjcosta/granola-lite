# Strategy for AI reflection - Not entirelly implemented
- Tools to explore: Try prompt variants for grounding; experiment with chunk sizes between 400–1200 tokens; evaluate how overlap impacts recall; test score thresholds in the 0.6–0.85 range.
- Prompt strategies to apply: Use explicit instructions like “use only context,” enforce a clear citation format, and include an insufficiency statement to improve faithfulness; keep temperature low (around 0.2) to reduce drift.
- Refinements to implement: Add chunk deduplication by hash to prevent duplicate citations; apply a threshold filter to reduce low-signal chunks
