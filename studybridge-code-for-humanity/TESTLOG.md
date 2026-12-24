# TESTLOG — StudyBridge MVP (2026-12-20, local build, not submitted)

## Checks run
- JS syntax: extracted `<script>` and ran `node --check` → OK.
- Sample bank completeness: 4 subjects (Math / English / Computer Science / Politics) × 3 questions = 12 `{q:` entries, each with hint, short answer, worked solution; cause + why per subject.
- Answer checking mirror test: normalization (case/space/punctuation-insensitive) verified, e.g. ` X=2 or x=3 ` matches `x=2 or x=3`; `-1` matches `-1`.
- Review queue dates: 1 < 3 < 7 day offsets verified; mastered → +7 days, shaky → +1 day in code.
- Dashboard math mirror: 2 Math items, 1 mastered → 50% solid, matches render formula.
- No real API key in code: only `Bearer ` + user-supplied localStorage key; `sk-` appears solely as input placeholder.
- Accessibility hooks present: 7 `aria-` attributes, focus-visible outline, large-text & high-contrast toggles, aria-live on diagnosis/feedback.

## Not yet tested (before submission)
- Real browser rendering + screenshots (home / diagnosis / practice / dashboard).
- Live DeepSeek diagnosis with a real user key (sample mode is the default path).
- GitHub Pages deployment and public repository creation.
- ≤3-minute demo video.

## 2026-12-24 re-test (pre-submission prep, still not deployed/submitted)
- Headless Chrome real rendering, scripted flow on a /tmp copy: home →
  "Try a sample mistake" → sample diagnosis (Concept gap, labelled offline)
  → 3 prescription questions answered correctly (-1 / x=2 or x=3 / 9x^2-2)
  → Finish → dashboard 1 logged / 1 mastered / 100% accuracy, review queue
  due 2026-12-31 (mastered +7d). Screenshots: screenshots/01–04.
- External refs audit: only api.deepseek.com endpoint (user-key only);
  no key-like strings; node --check on extracted JS: OK.
- Draft demo video synthesized locally from screenshots + burned captions
  (demo-video-draft.mp4, silent, labelled DRAFT — voiceover still to record).
- Not verified: live DeepSeek diagnosis with a real key; Pages deploy.
