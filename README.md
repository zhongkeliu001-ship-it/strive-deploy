# Strive — AI Study Management for Postgraduate Entrance Exam Preparation

Strive is a free, open-source study-management web app built for students preparing for China's national postgraduate entrance examination (考研). It runs entirely in the browser and is deployed on GitHub Pages, so anyone can use it without installing anything or creating an account.

**Live demo:** https://zhongkeliu001-ship-it.github.io/strive-deploy/strive/

> Maintainer's target (updated 2026-12-24): Applied Statistics master's, Dec 2027 exam — Politics + English II + 396 (math/logic/writing) + 432 Statistics. Reach: Shandong University 360–365; match: Guangdong University of Finance & Economics 350. Exam date is estimated (2027-12-25) until the official announcement.

## Why it exists

Exam preparation spans many months and several subjects. Students often lose track of how much time they actually spend on each subject and which topics are holding them back. Strive turns daily study into visible, reviewable data so students can adjust their plan before it is too late.

## Features

- **Goal card** with reach/match schools, per-subject target-score breakdown, four-stage plan (foundation → strengthening → pre-sprint → sprint) and milestone reminders, all computed from the current date
- **Daily study check-ins** across subjects (396 math, 432 statistics, English II, logic/writing; politics joins automatically from Jul 2027), on a 5.5h/day rhythm with a 3h busy-day floor
- **Study-time statistics** with per-subject totals and weekly summaries
- **AI weak-point diagnosis** that reads recent scores, identifies the weakest subject, explains likely causes, and suggests free study resources and practice questions
- **AI Q&A assistance** (DeepSeek) for questions that come up while studying
- **Daily recommendations** to keep preparation on track
- **CET-4 module** for English vocabulary and exam practice
- **Portfolio pages** showcasing related student projects

## Tech stack

- Vanilla HTML, CSS, and JavaScript (no build step)
- GitHub Pages for hosting
- DeepSeek API for AI question answering

## Getting started

Open the live demo above, or clone this repository and open `index.html` in a browser:

```bash
git clone https://github.com/zhongkeliu001-ship-it/strive-deploy.git
cd strive-deploy
# open index.html, or serve locally:
python3 -m http.server 8000
```

## Maintenance

This project is actively maintained by its primary maintainer, who handles feature development, bug fixes, content updates for each exam cycle, and deployment. Issues and pull requests are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md).

## Roadmap

- Deploy the companion 《396一本通》 textbook web edition and cross-link it with this dashboard
- More subjects and exam types beyond the postgraduate entrance exam
- Exportable study reports
- Improved weak-point diagnosis with longer score history

## License

MIT — see [LICENSE](LICENSE).
