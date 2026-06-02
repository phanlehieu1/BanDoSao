from .schemas import ChartResponse, InterpretResponse, InterpretSection


def interpret(chart: ChartResponse) -> InterpretResponse:
    return InterpretResponse(
        sections=[
            InterpretSection(
                key="sun",
                title="Mặt Trời ở Kim Ngưu",
                text="Bạn có xu hướng kiên định và coi trọng những điều bền vững.",
            ),
            InterpretSection(
                key="moon",
                title="Mặt Trăng ở Thiên Bình",
                text="Cảm xúc của bạn tìm kiếm sự cân bằng và hòa hợp.",
            ),
            InterpretSection(
                key="rising",
                title="Cung Mọc ở Xử Nữ",
                text="Bạn thường tạo ấn tượng chỉn chu, thực tế và quan sát kỹ.",
            ),
            InterpretSection(
                key="venus",
                title="Sao Kim ở Kim Ngưu",
                text="Trong tình cảm, bạn trân trọng sự chân thành và ổn định.",
            ),
            InterpretSection(
                key="mars",
                title="Sao Hỏa ở Song Tử",
                text="Bạn hành động linh hoạt và thích trao đổi ý tưởng.",
            ),
        ],
        summary="Đây là phần luận giải mẫu. Nội dung AI chi tiết sẽ được bổ sung ở giai đoạn tiếp theo.",
    )
