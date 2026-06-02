from fastapi import FastAPI, HTTPException, Query
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .astrology import compute_chart
from .geocoding import resolve_timezone, search_place
from .interpretation import interpret
from .schemas import ChartRequest, ChartResponse, ErrorBody, InterpretResponse, PlaceResult

app = FastAPI(title="Bản Đồ Sao API")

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
        "Dữ liệu đầu vào không hợp lệ.",
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(_request: object, exc: HTTPException) -> JSONResponse:
    message = exc.detail if isinstance(exc.detail, str) else "Yêu cầu không hợp lệ."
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
                "Không xác định được múi giờ từ tọa độ.",
            )
        return _error_response(
            502,
            "GEOCODE_FAILED",
            "Không thể tìm địa danh lúc này, vui lòng thử lại.",
        )
    except Exception:
        return _error_response(
            502,
            "GEOCODE_FAILED",
            "Không thể tìm địa danh lúc này, vui lòng thử lại.",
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
                "Không xác định được múi giờ từ tọa độ.",
            )
        return _error_response(
            500,
            "CALC_FAILED",
            "Không thể tính bản đồ sao từ dữ liệu đã nhập.",
        )
    except Exception:
        return _error_response(
            500,
            "CALC_FAILED",
            "Không thể tính bản đồ sao từ dữ liệu đã nhập.",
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
            "Hiện chưa luận giải được, vui lòng thử lại.",
        )
