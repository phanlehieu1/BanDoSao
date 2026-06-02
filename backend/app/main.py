from fastapi import FastAPI, Query
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .astrology import compute_chart
from .geocoding import search_place
from .interpretation import interpret
from .schemas import ChartRequest, ChartResponse, InterpretResponse, PlaceResult

app = FastAPI(title="Bản Đồ Sao API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    _request: object, _exc: RequestValidationError
) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "INVALID_INPUT",
                "message": "Dữ liệu đầu vào không hợp lệ.",
            }
        },
    )


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/geocode", response_model=list[PlaceResult])
def geocode(q: str = Query(min_length=1)) -> list[PlaceResult]:
    return search_place(q)


@app.post("/api/chart", response_model=ChartResponse)
def chart(req: ChartRequest) -> ChartResponse:
    return compute_chart(req)


@app.post("/api/interpret", response_model=InterpretResponse)
def chart_interpretation(chart_response: ChartResponse) -> InterpretResponse:
    return interpret(chart_response)
