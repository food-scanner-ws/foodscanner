# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Next.js (frontend) + Python FastAPI (backend) + Python PyTorch inference service + PostgreSQL/SQLite. Tailwind CSS for styling. PWA-enabled. Docker-composed deployment.

## Users

Primary user: a single health-conscious individual tracking daily food intake from their phone. Predominantly eats Indian vegetarian food. Uses the app at mealtimes—points their phone camera at a plate, confirms the AI's detection, and logs nutrition. Reviews progress on a dashboard and receives weekly email summaries.

## Product Purpose

A self-hosted food calorie and protein tracker that uses camera-based AI food recognition running entirely on the user's own server. The system detects food items, estimates quantities, and calculates nutrition from a structured database—never by asking a generic LLM to guess calories. Success means: accurate-enough detection to save manual entry time, transparent calculations the user can verify and correct, and a weekly email that keeps them accountable.

## Positioning

Unlike cloud-based food trackers (MyFitnessPal, Lose It), this system runs AI inference locally—no food images leave the user's server. Unlike generic LLM calorie estimates, the architecture enforces a deterministic pipeline: image → food detection → quantity estimation → nutrition database → calculation. The model layer is swappable without touching the application.

## Operating Context

- Used on a phone browser at meal times (breakfast, lunch, dinner, snacks).
- Backend and inference server run on a personal Linux server with optional GPU.
- Camera captures food photos; inference runs on the local server.
- Nutrition results are reviewed, corrected if needed, and logged.
- Dashboard is checked periodically for progress.
- Weekly email report arrives every Sunday.

## Capabilities and Constraints

### Confirmed capabilities
- Camera-based food scanning via browser Camera API
- Local AI inference with replaceable model interface (YOLO, SAM, multimodal, custom)
- Structured nutrition database (calories, protein, carbs, fat per 100g)
- Deterministic nutrition calculation: quantity_g / 100 × value_per_100g
- Manual correction of food items, quantities, and units
- Daily meal logging (breakfast, lunch, dinner, snacks)
- Dashboard with daily/weekly totals, progress bars, charts
- Calendar/history view with day/week/month filtering
- Automated weekly Sunday email report
- User profile with configurable targets (calories, protein, weight, height, age, activity, goal)
- JWT authentication
- Docker-composed deployment with separate services
- Privacy-first: images stay local, optional auto-deletion after inference
- Reference-object calibration for improved quantity estimation (optional)

### Constraints
- Image-based quantity estimation is acknowledged as approximate; never claimed exact
- Confidence scores shown; low-confidence results flagged
- Indian vegetarian foods are first-class; database must be extensible
- Weight types distinguished: raw, cooked, piece/count, volume
- No food images sent to third-party APIs
- No secrets in source code; environment variables for all credentials

### Undecided
- Specific AI model for initial deployment (architecture is model-agnostic; mock service for development)
- Multi-user support (single-user MVP, extensible later)

## Evidence on Hand

No existing codebase, brand assets, testimonials, or production data. The brief provides a detailed nutrition database seed list of 27+ Indian foods. No real AI model is pre-selected; the system must work with a mock inference service during development.

## Product Principles

1. **Transparency over magic**: Every calorie number traces back to a visible quantity × database value. Estimates are labeled as estimates.
2. **Local-first privacy**: Food images and inference stay on the user's server. No third-party AI APIs.
3. **Swappable intelligence**: The AI model is a plug behind a clean API. The app works the same whether it's YOLO, a multimodal model, or a mock.
4. **Phone-first, plate-first**: The entire experience is designed for one hand, one camera, one meal at a time.
5. **Honest accountability**: Weekly reports show real data, not gamified streaks. The system helps the user see their patterns.

## Accessibility & Inclusion

Standard WCAG 2.1 AA compliance. Large touch targets for mobile use. High contrast for outdoor/kitchen use. Screen reader support for nutrition data.
