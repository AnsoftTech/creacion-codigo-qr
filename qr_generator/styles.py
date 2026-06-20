from dataclasses import dataclass, field


@dataclass
class QRStyle:
    fill_color: str = "black"
    back_color: str = "white"
    gradient: dict | None = None
    module_shape: str = "square"
    logo_path: str | None = None
    logo_scale: float = 0.3
    box_size: int = 10
    border: int = 1

    def __post_init__(self):
        valid_shapes = ("square", "circle", "rounded")
        if self.module_shape not in valid_shapes:
            raise ValueError(f"module_shape must be one of {valid_shapes}")
        if not 0.1 <= self.logo_scale <= 0.4:
            raise ValueError("logo_scale must be between 0.1 and 0.4")
        if self.gradient:
            required_keys = {"start_color", "end_color", "direction"}
            if not required_keys.issubset(self.gradient.keys()):
                raise ValueError(f"gradient must contain keys: {required_keys}")
            valid_directions = ("horizontal", "vertical", "diagonal")
            if self.gradient["direction"] not in valid_directions:
                raise ValueError(f"gradient direction must be one of {valid_directions}")
