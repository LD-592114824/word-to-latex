"""Plan CQU figure widths without changing any source aspect ratio."""
from dataclasses import dataclass
from fractions import Fraction

BODY_WIDTH_MM = 150.0
PAIR_GAP_MM = 6.0
COLUMN_EDGE_TOLERANCE_MM = 0.10
PANEL_MIN_MM = 60.0
PANEL_MAX_MM = 75.0
MEDIUM_MIN_MM = 120.0
FULL_MIN_MM = 140.0


class RedesignRequired(ValueError):
    """The existing content cannot meet the requested figure layout."""


@dataclass(frozen=True)
class Panel:
    aspect: Fraction
    word_width_mm: float
    min_readable_mm: float = 0.0


@dataclass(frozen=True)
class PairPlan:
    left_mm: float
    right_mm: float
    heights_mm: tuple[float, ...]
    row_left_mm: tuple[float, ...]
    row_right_mm: tuple[float, ...]
    column_edge_delta_mm: float


def select_single_width(panel: Panel, available_mm: float = BODY_WIDTH_MM,
                        max_height_mm: float | None = None, *, flex: int = 0) -> tuple[str, float]:
    if flex not in (0,5,10):raise ValueError("flex")
    lower = max(MEDIUM_MIN_MM*(100-flex)/100, panel.min_readable_mm)
    upper = min(available_mm, BODY_WIDTH_MM)
    if max_height_mm is not None:
        upper = min(upper, max_height_mm * float(panel.aspect))
    if upper < lower:
        raise RedesignRequired(
            f"可用宽度上限 {upper:.2f} mm 小于所需 {lower:.2f} mm，"
            "保留原比例无法同时满足版面与尺寸要求"
        )
    width = round(min(max(panel.word_width_mm, lower), upper), 6)
    return ("full" if width >= FULL_MIN_MM else "medium", width)


def select_pair_grid(panels: list[Panel], available_mm: float = BODY_WIDTH_MM, *, flex: int = 0) -> PairPlan:
    if flex not in (0,5,10):raise ValueError("flex")
    low,high = PANEL_MIN_MM*(100-flex)/100,PANEL_MAX_MM*(100+flex)/100
    if len(panels) < 2 or len(panels) % 2:
        raise RedesignRequired(f"分图共 {len(panels)} 幅，左右配对要求偶数幅")
    rows = list(zip(panels[::2], panels[1::2], strict=True))
    if any(panel.aspect <= 0 for panel in panels):
        raise ValueError("图片宽高比必须为正数")

    # For a fixed total, each image width is its share of the row's image
    # area. Equal heights and the original aspect ratios determine those shares.
    shares = [left.aspect / (left.aspect + right.aspect) for left, right in rows]
    lower = max(
        max(max(low, left.min_readable_mm) / float(share),
            max(low, right.min_readable_mm) / float(1 - share))
        for (left, right), share in zip(rows, shares, strict=True)
    )
    row_limit = min(available_mm, BODY_WIDTH_MM)
    upper = min(row_limit - PAIR_GAP_MM,
                high / float(max(max(shares), 1 - min(shares))))
    if lower > upper + 1e-9:
        raise RedesignRequired(
            f"保持原比例和同行等高时，所需最小整排宽度为 {lower + PAIR_GAP_MM:.3f} mm，"
            f"宽度上限为 {upper + PAIR_GAP_MM:.3f} mm。"
            f"请重新构图以满足双列每幅 {low:g}–{high:g} mm、间距 6 mm 和版心上限 {row_limit:g} mm"
        )

    # The two inner edges move by the same amount. The range, rather than
    # successive differences, tests every pair of rows, including continuations.
    share_span = float(max(shares) - min(shares))
    if share_span:
        minimum_delta = lower * share_span
        if minimum_delta > COLUMN_EDGE_TOLERANCE_MM + 1e-9:
            raise RedesignRequired(
                f"保持原比例与同行等高时，列边缘最小偏差为 {minimum_delta:.4f} mm，"
                f"超过 {COLUMN_EDGE_TOLERANCE_MM:.2f} mm，请重新构图"
            )
        upper = min(upper, COLUMN_EDGE_TOLERANCE_MM / share_span)
    preferred = sum(panel.word_width_mm for panel in panels) / len(rows)
    total = min(max(preferred, lower), upper)
    lefts = tuple(total * float(share) for share in shares)
    rights = tuple(total - left for left in lefts)
    left_reference = (min(lefts) + max(lefts)) / 2
    heights = tuple(total / float(left.aspect + right.aspect) for left, right in rows)
    return PairPlan(left_reference, total - left_reference, heights,
                    lefts, rights, total * share_span)


def native_aspect(width: int, height: int, crop: dict[str, int] | None = None,
                  quarter_turn: bool = False) -> Fraction:
    crop = crop or {}
    if any(crop.values()):
        # Use the same integer bounds as the crop-preserving asset exporter.
        width = round(width * Fraction(100000 - crop.get("r", 0), 100000)) - round(
            width * Fraction(crop.get("l", 0), 100000))
        height = round(height * Fraction(100000 - crop.get("b", 0), 100000)) - round(
            height * Fraction(crop.get("t", 0), 100000))
    if width <= 0 or height <= 0:
        raise ValueError("图像或原稿裁切后的可见区域尺寸无效")
    return Fraction(height, width) if quarter_turn else Fraction(width, height)