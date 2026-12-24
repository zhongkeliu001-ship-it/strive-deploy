# FloodLens test log

Date: 2026-12-19 (local build, not deployed, not submitted)

## Checks run

1. **HTML/content checks** (Python): Open-Meteo endpoint present; AI-use
   disclosure footer present; labelled sample-data badge present; no
   API-key-like strings (`api_key` / `sk-…`) anywhere in the file. ✅
2. **JS syntax**: extracted the `<script>` block and ran `node --check`. ✅
3. **Scoring model, hand-calculated case**:
   `riskScore(rain24=50, peak=15, rain6=30, lowLying=0.8, drainage=0.4)`
   = 40·0.5 + 25·0.5 + 15·0.5 + 10·0.8 + 10·0.6
   = 20 + 12.5 + 7.5 + 8 + 6 = **54**, band **Orange**. Code returns 54. ✅
4. **Bounds**: zero rain + perfect drainage + high ground → 0;
   extreme rain + worst district → capped at 100. ✅
5. **Sample-data path**: `sampleHourly()` returns 72 deterministic values;
   summary gives rain24 = 100.5 mm, peak = 13.1 mm/h, rain6 = 3.0 mm,
   peak index within the first 24 h. ✅ (A heavy demo storm by design, so the
   heatmap shows orange/red districts without live data.)
6. **Simulator monotonicity**: raising drainage 0.4 → 0.7 lowers the score;
   scaling rain ×1.5 raises it. ✅
7. **Data shape**: 8 districts, 5 selectable cities with coordinates. ✅

## Not tested here

- Live Open-Meteo fetch from a browser (network-dependent). The code path is
  guarded: any fetch/parse failure or short series falls back to labelled
  sample data, which is tested above. Verify once in a real browser before
  submission and screenshot both live and sample modes.
- Visual layout on real devices (responsive breakpoints are in CSS; confirm
  with screenshots at submission time).

## 2026-12-24 re-test (pre-submission prep, still not deployed/submitted)
- Headless Chrome (Playwright chromium-1255) real rendering, scripted clicks on
  a /tmp copy (original index.html untouched): sample-data mode badge visible,
  KPI 100.5mm/13.1mm, 8-district heatmap all Orange (55–67), what-if sliders
  1.5× rain / +30% drainage recompute scores, mobile 390×844 no overflow.
  Screenshots: screenshots/01–04.
- External refs audit: only open-meteo.com credit link + api.open-meteo.com
  forecast endpoint; no key-like strings; node --check on extracted JS: OK.
- Not verified this run: live Open-Meteo fetch in a real browser network
  (fallback path verified). Verify after Pages deploy, before submitting.
