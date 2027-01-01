# TOUCHLINE 26: The Manager's Decision

[한국어](README.md) | **English**

A web app that revisits the six real Group A matches of the 2026 World Cup from the manager's seat. At a given moment you choose a substitution, a role and team instructions. The app explains the benefits and risks, then compares your decision with what the real manager did.

> This is an unofficial, independent project with no connection to FIFA, any football association, club or player. **The tactical decision fit is calculated with rules I defined. It is not a win probability or a player rating.**

![Tactics screen](docs/submission-screenshots/06-tactics-before.png)

## Project Details

| Item | Details |
|---|---|
| Type | Individual project |
| Background | [DACON monthly hackathon on World Cup tactics](https://daker.ai/public/hackathons/world-cup-manager-tactics-web-challenge) (Jul 6 – Aug 18, 2026) |
| Scope | 4 teams (South Korea, Czech Republic, Mexico, South Africa), 6 matches, 13 missions, 104 players |
| Stack | Next.js 16, React 19, TypeScript, Tailwind CSS 4, dnd-kit, Vitest |
| AI assistance | Codex was used for code, UI, documentation and browser checks |

The app interface is in Korean.

## User Flow

Choose a team → review the match and mission → pick a substitution, role and instructions → check fit and risks → confirm → compare with the real decision → view the team report

Clicking is the main control. Drag and drop is an experimental desktop feature.

## Architecture

```mermaid
flowchart LR
    A[Match and squad JSON] --> B[Data validation]
    B --> C[Only facts known at mission time]
    C --> D[Tactics screen]
    D --> E[Rule-based fit score]
    E --> F[Confirm decision]
    F --> G[Result: compare with the real decision]
    F --> H[Team report]
```

- **No server database or external API key.** Decisions are stored only in the user's browser.
- **No future information.** Later events, the final score and the real manager's decision are not sent to the tactics screen. An automated check enforces this.

## How the Fit Score Works

The score combines roles, team instructions, condition estimated from minutes played and the tactical matchup on a 0–100 scale, then subtracts penalties for identified risks. The distribution of all 440,208 valid combinations across the 13 missions is precomputed to show where a decision ranks.

I set the rules and weights myself. They have not been validated against real match outcomes.

## Data

- Squads, substitutions, goals and cards are facts checked against public FIFA sources and stored in a new structure. URLs and access dates are in [sourceRegistry.json](src/data/sources/sourceRegistry.json).
- Source PDFs, article text, official logos, player photos and broadcast images are not included.
- I could not find player performance data that was both comparable and licensed for reuse. **Ability ratings for all 104 players are therefore left empty** and are not used in the score.

## Run Locally

Requires Node.js 24 and npm 11.

```bash
npm ci
npm run dev
```

Open `http://localhost:3000`.

## Tests

```bash
npm run lint
npm run test
npm run data:validate
npm run build
npm run data:future-leakage
```

GitHub Actions runs these checks along with license inventory and score distribution checks. A production-build Playwright smoke test is configured for Chromium, Firefox and WebKit in desktop and narrow viewports. It checks mission selection, substitution, reload, missing-state recovery and HTTP 404. Firefox uses a narrow desktop viewport, not mobile emulation. See Actions for observed results. This does not establish compatibility with physical mobile devices, branded browsers or a public deployment.

Run `python scripts/browser_smoke.py --browser chromium --browser firefox --browser webkit` after installing Playwright 1.62.0 and its three browser engines and starting the local production server. Once a real deployment URL exists, add `--base-url https://your-deployment-origin` to check it externally.

## Limitations

- The fit score has not been compared with match results or expert judgment.
- Condition is an estimate based only on minutes played.
- Keyboard-only use, drag and drop, the Safari application and physical mobile devices have not been tested.
- There is no public deployment.

## Rights and License

This repository has no open-source license. Please ask before reusing the code. Third-party packages and materials belong to their respective owners. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and the [asset record](docs/ASSET_MANIFEST.md).
