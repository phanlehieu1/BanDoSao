# Detailed Interpretation And Contextual Ask Design

## Goal

Build a richer AI interpretation experience for the astrology chart. Users should be able to read structured sections for personality, love, career, inner life, motivation, and practical guidance, then ask follow-up questions about the current chart without adding a database or login.

## Branch And Isolation

Work happens on `feat/detailed-interpretation`, branched from `feat/ui-redesign`. Do not merge to `main` until the UI redesign branch is accepted or this branch is intentionally rebased onto the chosen stable base.

## Backend Design

Keep `POST /api/interpret` backward-compatible:

- Request remains `ChartResponse`.
- Response remains `InterpretResponse`.
- Each section still includes `key`, `title`, and `text`.
- Add optional structured fields to each section: `overview`, `strengths`, `challenges`, `advice`, and `keywords`.
- Add new section keys for richer life areas: `overview`, `love`, `career`, `inner`, `drive`, and `guidance`.
- Continue accepting the five existing keys (`sun`, `moon`, `rising`, `venus`, `mars`) from older model responses and normalize them into the new display order where possible.

Add `POST /api/interpret/ask`:

- Request: `chart`, `topic`, `question`, and bounded `history`.
- Response: `answer`, `topic`, and optional `followups`.
- The backend is stateless. The frontend owns conversation state and sends a trimmed history with each request.
- The prompt must use the current chart and conversation history, refuse unsafe certainty, avoid medical/legal/financial-professional claims, and keep answers warm and practical.

## Frontend Design

Replace the flat interpretation cards with a detail-oriented reader:

- Summary panel remains at the top.
- Desktop: tabbed section reader for the main interpretation areas.
- Mobile: the same tabs may wrap; content remains stacked and readable.
- Each section renders structured blocks when present: overview, strengths, challenges, advice, keywords.
- Fallback: if the backend only returns `text`, render the legacy paragraph cleanly.

Add an "Ask deeper" panel:

- Topic selector: love, career, family, money, personality, timing, other.
- Free-text question box.
- Submit button with loading state.
- Conversation transcript with user/AI turns.
- Clear conversation button.
- Reset conversation whenever the chart changes.
- Keep only the latest 8 turns in the request history to avoid unbounded prompt growth.

## Data Flow

1. User creates a chart.
2. User clicks the interpretation button.
3. Frontend calls `POST /api/interpret`.
4. Backend extracts chart context, builds a structured prompt, calls the AI provider, parses JSON, and falls back gracefully on errors.
5. Frontend renders summary plus rich sections.
6. User asks a follow-up question.
7. Frontend sends chart, selected topic, question, and recent history to `POST /api/interpret/ask`.
8. Backend builds a contextual Q&A prompt and returns one answer plus optional suggested follow-up questions.

## Error Handling

- `/api/interpret` keeps returning a friendly fallback `InterpretResponse` instead of a hard 500 when the AI provider fails.
- `/api/interpret/ask` returns a friendly `AskResponse` fallback if the provider fails.
- Frontend shows non-blocking alerts and preserves the current chart/interpretation when a follow-up request fails.

## Testing

Backend:

- Prompt context includes love/career/MC/aspect data where available.
- Parser accepts structured sections.
- Parser accepts legacy `text`-only sections.
- `/api/interpret/ask` uses chart, topic, question, and bounded history.
- AI failure returns friendly fallback responses.

Frontend:

- TypeScript build passes with new response/request types.
- Interpretation component renders structured fields and legacy text fallback.
- Ask panel resets on chart change and trims history before sending.

## Scope Limits

- No database.
- No authentication.
- No persisted cross-session chat history.
- No prediction engine beyond AI interpretation of the computed chart.
- No medical, legal, investment, or deterministic life-event advice.
