from dataclasses import dataclass


@dataclass(frozen=True)
class Area:
    left: int
    top: int
    width: int
    height: int

    def __post_init__(self) -> None:
        if self.width <= 0 or self.height <= 0:
            raise ValueError("A área de captura deve ter largura e altura positivas.")

    def fits_within(self, bounds: "Area") -> bool:
        return (
            self.left >= bounds.left
            and self.top >= bounds.top
            and self.left + self.width <= bounds.left + bounds.width
            and self.top + self.height <= bounds.top + bounds.height
        )

    def as_monitor(self) -> dict[str, int]:
        return {
            "left": self.left,
            "top": self.top,
            "width": self.width,
            "height": self.height,
        }
