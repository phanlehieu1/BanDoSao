# Detailed Interpretation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build structured chart interpretation sections plus a contextual "ask deeper" AI Q&A flow.

**Architecture:** Backend remains stateless and owns AI prompt construction/parsing. Frontend owns current chart state, interpretation state, and bounded conversation history. Existing `/api/interpret` stays backward-compatible while a new `/api/interpret/ask` endpoint supports follow-up questions.

**Tech Stack:** Python, FastAPI, Pydantic, pytest, React, TypeScript, Vite, Tailwind CSS.

---

## File Structure

- Modify `backend/app/schemas.py`: extend interpretation models and add ask request/response models.
- Modify `backend/app/interpretation.py`: enrich chart extraction, structured prompt, parser fallback, and ask helper.
- Modify `backend/app/main.py`: wire `POST /api/interpret/ask`.
- Modify `backend/tests/test_interpretation.py`: add backend behavior tests first.
- Modify `backend/tests/test_api.py`: add API route test for ask endpoint.
- Modify `frontend/src/types.ts`: mirror backend types.
- Modify `frontend/src/api.ts`: add `askInterpretation(...)`.
- Modify `frontend/src/components/Interpretation.tsx`: render structured detail sections and ask panel.

## Task 1: Backend Schemas And API Tests

**Files:**
- Modify: `backend/app/schemas.py`
- Modify: `backend/tests/test_api.py`

- [ ] **Step 1: Write failing API route test**

Add a test in `backend/tests/test_api.py` that monkeypatches `main.ask_interpretation`, posts to `/api/interpret/ask`, and asserts the route passes `chart`, `topic`, `question`, and `history`.

```python
def test_ask_interpretation_calls_interpretation_module(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen: list[object] = []

    def fake_ask(payload):
        seen.append(payload)
        return {
            "topic": payload.topic,
            "answer": "Cau tra loi theo la so.",
            "followups": ["Hoi tiep ve su nghiep"],
        }

    monkeypatch.setattr(main, "ask_interpretation", fake_ask)

    response = client.post(
        "/api/interpret/ask",
        json={
            "chart": make_chart().model_dump(),
            "topic": "career",
            "question": "Cong viec nao phu hop voi toi?",
            "history": [
                {"role": "user", "content": "Toi muon hoi ve dinh huong."},
                {"role": "assistant", "content": "Hay nhin vao MC va nha 10."},
            ],
        },
    )

    assert response.status_code == 200
    assert response.json()["topic"] == "career"
    assert response.json()["answer"] == "Cau tra loi theo la so."
    assert len(seen) == 1
    assert seen[0].question == "Cong viec nao phu hop voi toi?"
    assert len(seen[0].history) == 2
```

- [ ] **Step 2: Run test to verify it fails**

Run: `backend\.venv\Scripts\python.exe -m pytest backend\tests\test_api.py::test_ask_interpretation_calls_interpretation_module -q`

Expected: FAIL because schema/route does not exist.

- [ ] **Step 3: Add schema models**

In `backend/app/schemas.py`, extend interpretation types:

```python
InterpretSectionKey = Literal[
    "overview",
    "love",
    "career",
    "inner",
    "drive",
    "guidance",
    "sun",
    "moon",
    "rising",
    "venus",
    "mars",
]
AskTopic = Literal[
    "love",
    "career",
    "family",
    "money",
    "personality",
    "timing",
    "other",
]
ChatRole = Literal["user", "assistant"]

class InterpretSection(ApiModel):
    key: InterpretSectionKey
    title: str
    text: str
    overview: str | None = None
    strengths: list[str] = Field(default_factory=list)
    challenges: list[str] = Field(default_factory=list)
    advice: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)

class InterpretResponse(ApiModel):
    sections: list[InterpretSection] = Field(min_length=5, max_length=8)
    summary: str

class ChatMessage(ApiModel):
    role: ChatRole
    content: str = Field(min_length=1, max_length=2000)

class AskInterpretRequest(ApiModel):
    chart: ChartResponse
    topic: AskTopic
    question: str = Field(min_length=1, max_length=1000)
    history: list[ChatMessage] = Field(default_factory=list, max_length=10)

class AskInterpretResponse(ApiModel):
    topic: AskTopic
    answer: str
    followups: list[str] = Field(default_factory=list, max_length=3)
```

- [ ] **Step 4: Wire temporary route import and route**

In `backend/app/main.py`, import the new models and `ask_interpretation`, then add:

```python
@app.post(
    "/api/interpret/ask",
    response_model=AskInterpretResponse,
    responses={422: {"model": ErrorBody}},
)
def ask_chart_interpretation(
    request: AskInterpretRequest,
) -> AskInterpretResponse | JSONResponse:
    try:
        return ask_interpretation(request)
    except Exception:
        return AskInterpretResponse(
            topic=request.topic,
            answer="Hien chua the tra loi cau hoi nay, vui long thu lai.",
            followups=[],
        )
```

- [ ] **Step 5: Run test to verify it passes**

Run: `backend\.venv\Scripts\python.exe -m pytest backend\tests\test_api.py::test_ask_interpretation_calls_interpretation_module -q`

Expected: PASS.

## Task 2: Backend Detailed Interpretation

**Files:**
- Modify: `backend/app/interpretation.py`
- Modify: `backend/tests/test_interpretation.py`

- [ ] **Step 1: Write failing tests for rich context and structured parsing**

Add tests that assert:

- `extract_chart_context(make_chart())` includes planets, angles, aspects, and life areas.
- `build_prompt(...)` asks for overview/love/career/inner/drive/guidance.
- `_parse_response(...)` accepts structured fields and legacy `text` fallback.
- `interpret(...)` calls AI with `max_tokens >= 3500`.

Use existing mocked SDK style in `backend/tests/test_interpretation.py`.

- [ ] **Step 2: Run tests to verify they fail**

Run: `backend\.venv\Scripts\python.exe -m pytest backend\tests\test_interpretation.py -q`

Expected: FAIL on missing context/fields/token changes.

- [ ] **Step 3: Implement rich context extraction**

Add a helper such as:

```python
def extract_chart_context(chart: ChartResponse) -> dict[str, object]:
    planets = {planet.name: planet for planet in chart.planets}
    return {
        "identity": {
            "sun": _planet_context(planets["Sun"]),
            "moon": _planet_context(planets["Moon"]),
            "rising": _angle_context(chart.angles.ascendant),
        },
        "love": {
            "venus": _planet_context(planets["Venus"]),
            "mars": _planet_context(planets["Mars"]),
        },
        "career": {
            "mc": _angle_context(chart.angles.mc),
            "tenth_house": _house_context(chart, 10),
        },
        "aspects": _important_aspects(chart),
    }
```

Keep `extract_highlights(...)` as a compatibility wrapper if existing tests or code still use it.

- [ ] **Step 4: Implement structured prompt and parser**

Set the new section order:

```python
SECTION_KEYS = ("overview", "love", "career", "inner", "drive", "guidance")
LEGACY_SECTION_KEY_MAP = {
    "sun": "overview",
    "moon": "inner",
    "rising": "overview",
    "venus": "love",
    "mars": "drive",
}
```

Parser rules:

- Accept `overview`, `strengths`, `challenges`, `advice`, `keywords` if present.
- If `text` is missing but `overview` is present, use `overview` as `text`.
- If the model returns legacy keys, normalize into the new keys without duplicate sections.
- Return fallback if required content is missing.

- [ ] **Step 5: Increase token budget and fallback quality**

Use `max_tokens=3500` or `4000` in `interpret(...)`.

Fallback response should contain new section keys and friendly placeholder text.

- [ ] **Step 6: Run backend interpretation tests**

Run: `backend\.venv\Scripts\python.exe -m pytest backend\tests\test_interpretation.py -q`

Expected: PASS.

## Task 3: Backend Ask Endpoint Logic

**Files:**
- Modify: `backend/app/interpretation.py`
- Modify: `backend/tests/test_interpretation.py`

- [ ] **Step 1: Write failing ask tests**

Add tests for:

- `ask_interpretation(...)` trims history to the latest 8 messages.
- Prompt includes topic, question, chart context, and history.
- AI JSON response parses into `AskInterpretResponse`.
- SDK failure returns fallback answer.

- [ ] **Step 2: Run tests to verify they fail**

Run: `backend\.venv\Scripts\python.exe -m pytest backend\tests\test_interpretation.py -q`

Expected: FAIL on missing ask helper.

- [ ] **Step 3: Implement ask helper**

Add:

```python
def ask_interpretation(request: AskInterpretRequest) -> AskInterpretResponse:
    context = extract_chart_context(request.chart)
    prompt = build_ask_prompt(
        context=context,
        topic=request.topic,
        question=request.question,
        history=request.history[-8:],
    )
    try:
        client = _client()
        message = client.messages.create(
            model=settings.ai_model,
            max_tokens=1800,
            system=ASK_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )
        return _parse_ask_response(_message_text(message), request.topic)
    except Exception:
        return AskInterpretResponse(
            topic=request.topic,
            answer="Hien chua the tra loi cau hoi nay. Ban co the thu lai sau it phut.",
            followups=[],
        )
```

Extract `_client()` so `interpret(...)` and `ask_interpretation(...)` use the same Anthropic config.

- [ ] **Step 4: Run backend tests**

Run: `backend\.venv\Scripts\python.exe -m pytest backend\tests -q`

Expected: PASS.

## Task 4: Frontend Types And API

**Files:**
- Modify: `frontend/src/types.ts`
- Modify: `frontend/src/api.ts`

- [ ] **Step 1: Add TypeScript types**

Mirror backend:

```ts
export type InterpretSectionKey =
  | "overview"
  | "love"
  | "career"
  | "inner"
  | "drive"
  | "guidance"
  | "sun"
  | "moon"
  | "rising"
  | "venus"
  | "mars";

export type AskTopic =
  | "love"
  | "career"
  | "family"
  | "money"
  | "personality"
  | "timing"
  | "other";

export interface InterpretSection {
  key: InterpretSectionKey;
  title: string;
  text: string;
  overview?: string | null;
  strengths?: string[];
  challenges?: string[];
  advice?: string[];
  keywords?: string[];
}

export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
}

export interface AskInterpretRequest {
  chart: ChartResponse;
  topic: AskTopic;
  question: string;
  history: ChatMessage[];
}

export interface AskInterpretResponse {
  topic: AskTopic;
  answer: string;
  followups: string[];
}
```

- [ ] **Step 2: Add API function**

In `frontend/src/api.ts`:

```ts
export function askInterpretation(
  input: AskInterpretRequest,
): Promise<AskInterpretResponse> {
  return request("/api/interpret/ask", {
    method: "POST",
    body: JSON.stringify(input),
  });
}
```

- [ ] **Step 3: Run frontend build**

Run: `npm run build` from `frontend`.

Expected: PASS or fail only because `Interpretation.tsx` still needs Task 5 updates.

## Task 5: Frontend Detailed Reader And Ask Panel

**Files:**
- Modify: `frontend/src/components/Interpretation.tsx`

- [ ] **Step 1: Update section order and labels**

Use new display keys:

```ts
const SECTION_ORDER: InterpretSectionKey[] = [
  "overview",
  "love",
  "career",
  "inner",
  "drive",
  "guidance",
];
```

Provide labels and compact icons for each.

- [ ] **Step 2: Add active section state**

Add `activeSection`, derive `orderedSections`, and select the first available section when a new result arrives.

- [ ] **Step 3: Render structured detail blocks**

Create small render helpers inside the file:

```tsx
function DetailList({ title, items }: { title: string; items?: string[] }) {
  if (!items?.length) {
    return null;
  }
  return (
    <section className="rounded-lg border border-slate-800 bg-slate-950/30 p-4">
      <h4 className="text-xs font-semibold uppercase tracking-[0.16em] text-amber-200">
        {title}
      </h4>
      <ul className="mt-3 space-y-2 text-sm leading-6 text-slate-300">
        {items.map((item) => (
          <li key={item}>{item}</li>
        ))}
      </ul>
    </section>
  );
}
```

Render `overview || text`, strengths, challenges, advice, keywords.

- [ ] **Step 4: Add ask panel state**

State:

```ts
const [topic, setTopic] = useState<AskTopic>("love");
const [question, setQuestion] = useState("");
const [messages, setMessages] = useState<ChatMessage[]>([]);
const [askError, setAskError] = useState<string | null>(null);
const [isAsking, setIsAsking] = useState(false);
```

Reset messages/error/question when `chart` changes.

- [ ] **Step 5: Implement ask submit**

On submit:

- Ignore empty question.
- Create a user message.
- Send latest 8 existing messages plus user question.
- Append assistant response.
- Clear question.
- Keep UI enabled for another question.

- [ ] **Step 6: Render ask panel**

Add a panel below interpretation:

- Topic selector.
- Textarea.
- Submit button.
- Clear conversation button.
- Transcript.
- Follow-up suggestions as buttons that populate the textarea.

- [ ] **Step 7: Run frontend build**

Run: `npm run build` from `frontend`.

Expected: PASS.

## Task 6: Verification And Review

**Files:**
- Review all changed files.

- [ ] **Step 1: Run backend tests**

Run: `backend\.venv\Scripts\python.exe -m pytest backend\tests -q`

Expected: all tests PASS.

- [ ] **Step 2: Run frontend build**

Run: `npm run build` from `frontend`.

Expected: PASS.

- [ ] **Step 3: Run whitespace check**

Run: `git diff --check`

Expected: no output and exit code 0.

- [ ] **Step 4: Render smoke test**

Use local backend/frontend servers and Playwright if Browser plugin is not available:

- Load `http://127.0.0.1:5173/`.
- Confirm first meaningful screen renders.
- Submit or mock a chart.
- Confirm interpretation panel renders without framework overlay.
- Confirm ask panel accepts a question and shows a loading or mocked answer state.

- [ ] **Step 5: Request code review**

Dispatch reviewer sub-agent with the diff from the branch base to HEAD and fix Critical/Important issues.

- [ ] **Step 6: Commit and push**

Commit with message:

```bash
git commit -m "feat: add detailed interpretation and ask flow"
git push -u origin feat/detailed-interpretation
```
