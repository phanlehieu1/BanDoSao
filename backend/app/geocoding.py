from .schemas import PlaceResult


def search_place(q: str) -> list[PlaceResult]:
    if not q.strip():
        return []

    return [
        PlaceResult(
            display_name="Thành phố Hồ Chí Minh, Việt Nam",
            lat=10.7758439,
            lng=106.7017555,
            tz="Asia/Ho_Chi_Minh",
        )
    ]


def resolve_timezone(lat: float, lng: float) -> str:
    return "Asia/Ho_Chi_Minh"
