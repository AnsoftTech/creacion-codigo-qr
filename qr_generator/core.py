import math

import qrcode
from PIL import Image, ImageDraw

from qr_generator.styles import QRStyle
from qr_generator.exporters import export_png, export_svg, export_pdf


class QRGenerator:
    def __init__(self, content, style: QRStyle | None = None):
        self.content = content
        self.style = style or QRStyle()

    def generate(self, output_path: str) -> str:
        data = self.content.encode()

        qr = qrcode.QRCode(
            version=None,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=self.style.box_size,
            border=self.style.border,
        )
        qr.add_data(data)
        qr.make(fit=True)

        matrix = qr.get_matrix()
        image = self._render_image(qr, matrix)

        ext = output_path.rsplit(".", 1)[-1].lower() if "." in output_path else "png"

        if ext == "svg":
            export_svg(matrix, self.style, image, output_path)
        elif ext == "pdf":
            export_pdf(image, output_path)
        else:
            export_png(image, output_path)

        return output_path

    def _render_image(self, qr, matrix: list[list[bool]]) -> Image.Image:
        box = self.style.box_size
        border = self.style.border
        module_count = len(matrix)
        total = (module_count + border * 2) * box

        image = Image.new("RGBA", (total, total), self.style.back_color)
        draw = ImageDraw.Draw(image)

        for row_idx, row in enumerate(matrix):
            for col_idx, cell in enumerate(row):
                if not cell:
                    continue
                x = (col_idx + border) * box
                y = (row_idx + border) * box

                color = self.style.fill_color

                if self.style.module_shape == "circle":
                    center_x = x + box / 2
                    center_y = y + box / 2
                    radius = box * 0.85 / 2
                    draw.ellipse(
                        [center_x - radius, center_y - radius,
                         center_x + radius, center_y + radius],
                        fill=color,
                    )
                elif self.style.module_shape == "rounded":
                    corner = int(box * 0.3)
                    draw.rounded_rectangle(
                        [x, y, x + box, y + box],
                        radius=corner,
                        fill=color,
                    )
                else:
                    draw.rectangle([x, y, x + box, y + box], fill=color)

        if self.style.gradient:
            image = self._apply_gradient(image, matrix)

        if self.style.logo_path:
            image = self._overlay_logo(image)

        return image

    def _apply_gradient(self, image: Image.Image, matrix: list[list[bool]]) -> Image.Image:
        w, h = image.size
        grad = self.style.gradient
        start = self._parse_color(grad["start_color"])
        end = self._parse_color(grad["end_color"])
        direction = grad["direction"]

        gradient_img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

        for y in range(h):
            for x in range(w):
                if direction == "horizontal":
                    t = x / w
                elif direction == "vertical":
                    t = y / h
                else:
                    t = (x / w + y / h) / 2

                r = int(start[0] + (end[0] - start[0]) * t)
                g = int(start[1] + (end[1] - start[1]) * t)
                b = int(start[2] + (end[2] - start[2]) * t)
                gradient_img.putpixel((x, y), (r, g, b, 255))

        qr_mask = image.split()[3] if image.mode == "RGBA" else None

        box = self.style.box_size
        border = self.style.border
        mask = Image.new("L", (w, h), 0)
        mask_draw = ImageDraw.Draw(mask)

        for row_idx, row in enumerate(matrix):
            for col_idx, cell in enumerate(row):
                if not cell:
                    continue
                px = (col_idx + border) * box
                py = (row_idx + border) * box
                mask_draw.rectangle([px, py, px + box, py + box], fill=255)

        result = Image.new("RGBA", (w, h), self.style.back_color)
        result.paste(gradient_img, mask=mask)
        return result

    def _overlay_logo(self, image: Image.Image) -> Image.Image:
        logo = Image.open(self.style.logo_path).convert("RGBA")

        qr_w, qr_h = image.size
        logo_size = int(min(qr_w, qr_h) * self.style.logo_scale)
        logo = logo.resize((logo_size, logo_size), Image.LANCZOS)

        pos_x = (qr_w - logo_size) // 2
        pos_y = (qr_h - logo_size) // 2

        bg_padding = int(logo_size * 0.05)
        bg = Image.new("RGBA", (logo_size + bg_padding * 2, logo_size + bg_padding * 2), "white")
        image.paste(bg, (pos_x - bg_padding, pos_y - bg_padding))
        image.paste(logo, (pos_x, pos_y), logo)

        return image

    @staticmethod
    def _parse_color(color: str) -> tuple[int, int, int]:
        if color.startswith("#"):
            color = color.lstrip("#")
            return (
                int(color[0:2], 16),
                int(color[2:4], 16),
                int(color[4:6], 16),
            )
        from PIL import ImageColor
        return ImageColor.getrgb(color)
