from fastapi import FastAPI, HTTPException, Query
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .astrology import compute_chart
from .geocoding import resolve_timezone, search_place
from .interpretation import ask_interpretation, interpret
from .schemas import (
    AskInterpretRequest,
    AskInterpretResponse,
    ChartRequest,
    ChartResponse,
    ErrorBody,
    InterpretResponse,
    PlaceResult,
)

app = FastAPI(title="Ban Do Sao API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

ERROR_RESPONSES = {
    400: {"model": ErrorBody},
    422: {"model": ErrorBody},
    500: {"model": ErrorBody},
    502: {"model": ErrorBody},
    503: {"model": ErrorBody},
}


def _error_response(status_code: int, code: str, message: str) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={"error": {"code": code, "message": message}},
    )


def _is_timezone_error(exc: ValueError) -> bool:
    return "TIMEZONE_NOT_FOUND" in str(exc)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    _request: object, _exc: RequestValidationError
) -> JSONResponse:
    return _error_response(
        422,
        "INVALID_INPUT",
        "Du lieu dau vao khong hop le.",
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(_request: object, exc: HTTPException) -> JSONResponse:
    message = exc.detail if isinstance(exc.detail, str) else "Yeu cau khong hop le."
    return _error_response(exc.status_code, "INVALID_INPUT", message)


@app.get("/api/health", response_model=dict[str, str])
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get(
    "/api/geocode",
    response_model=list[PlaceResult],
    responses=ERROR_RESPONSES,
)
def geocode(q: str = Query(min_length=1)) -> list[PlaceResult] | JSONResponse:
    try:
        return search_place(q)
    except ValueError as exc:
        if _is_timezone_error(exc):
            return _error_response(
                400,
                "TIMEZONE_NOT_FOUND",
                "Khong xac dinh duoc mui gio tu toa do.",
            )
        return _error_response(
            502,
            "GEOCODE_FAILED",
            "Khong the tim dia danh luc nay, vui long thu lai.",
        )
    except Exception:
        return _error_response(
            502,
            "GEOCODE_FAILED",
            "Khong the tim dia danh luc nay, vui long thu lai.",
        )


@app.post("/api/chart", response_model=ChartResponse, responses=ERROR_RESPONSES)
def chart(req: ChartRequest) -> ChartResponse | JSONResponse:
    try:
        if req.tz is None:
            tz = resolve_timezone(req.lat, req.lng)
            req = req.model_copy(update={"tz": tz})
        return compute_chart(req)
    except ValueError as exc:
        if _is_timezone_error(exc):
            return _error_response(
                400,
                "TIMEZONE_NOT_FOUND",
                "Khong xac dinh duoc mui gio tu toa do.",
            )
        return _error_response(
            500,
            "CALC_FAILED",
            "Khong the tinh ban do sao tu du lieu da nhap.",
        )
    except Exception:
        return _error_response(
            500,
            "CALC_FAILED",
            "Khong the tinh ban do sao tu du lieu da nhap.",
        )


@app.post(
    "/api/interpret",
    response_model=InterpretResponse,
    responses=ERROR_RESPONSES,
)
def chart_interpretation(chart_response: ChartResponse) -> InterpretResponse | JSONResponse:
    try:
        return interpret(chart_response)
    except Exception:
        return _error_response(
            503,
            "AI_UNAVAILABLE",
            "Hien chua luan giai duoc, vui long thu lai.",
        )


@app.post(
    "/api/interpret/ask",
    response_model=AskInterpretResponse,
    responses=ERROR_RESPONSES,
)
def ask_chart_interpretation(
    request: AskInterpretRequest,
) -> AskInterpretResponse:
    try:
        return ask_interpretation(request)
    except Exception:
        return AskInterpretResponse(
            topic=request.topic,
            answer="Hien chua the tra loi cau hoi nay, vui long thu lai.",
            followups=[],
        )
