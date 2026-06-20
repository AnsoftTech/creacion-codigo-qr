import base64
import io
import xml.etree.ElementTree as ET

from PIL import Image


def export_png(image: Image.Image, path: str):
    image.save(path, format="PNG")


def export_svg(matrix: list[list[bool]], style, image: Image.Image, path: str):
    box_size = style.box_size
    border = style.border
    module_count = len(matrix)
    total_size = (module_count + border * 2) * box_size

    svg_ns = "http://www.w3.org/2000/svg"
    xlink_ns = "http://www.w3.org/1999/xlink"
    ET.register_namespace("", svg_ns)
    ET.register_namespace("xlink", xlink_ns)

    root = ET.Element("svg", {
        "xmlns": svg_ns,
        "xmlns:xlink": xlink_ns,
        "viewBox": f"0 0 {total_size} {total_size}",
        "width": str(total_size),
        "height": str(total_size),
    })

    ET.SubElement(root, "rect", {
        "width": str(total_size),
        "height": str(total_size),
        "fill": style.back_color,
    })

    defs = None
    fill_attr = style.fill_color

    if style.gradient:
        defs = ET.SubElement(root, "defs")
        grad = ET.SubElement(defs, "linearGradient", {"id": "qr-gradient"})
        direction = style.gradient["direction"]
        if direction == "horizontal":
            grad.set("x1", "0%"); grad.set("y1", "0%")
            grad.set("x2", "100%"); grad.set("y2", "0%")
        elif direction == "vertical":
            grad.set("x1", "0%"); grad.set("y1", "0%")
            grad.set("x2", "0%"); grad.set("y2", "100%")
        else:
            grad.set("x1", "0%"); grad.set("y1", "0%")
            grad.set("x2", "100%"); grad.set("y2", "100%")
        ET.SubElement(grad, "stop", {
            "offset": "0%",
            "stop-color": style.gradient["start_color"],
        })
        ET.SubElement(grad, "stop", {
            "offset": "100%",
            "stop-color": style.gradient["end_color"],
        })
        fill_attr = "url(#qr-gradient)"

    for row_idx, row in enumerate(matrix):
        for col_idx, cell in enumerate(row):
            if not cell:
                continue
            x = (col_idx + border) * box_size
            y = (row_idx + border) * box_size

            if style.module_shape == "circle":
                r = box_size / 2
                ET.SubElement(root, "circle", {
                    "cx": str(x + r),
                    "cy": str(y + r),
                    "r": str(r * 0.85),
                    "fill": fill_attr,
                })
            elif style.module_shape == "rounded":
                radius = str(box_size * 0.3)
                ET.SubElement(root, "rect", {
                    "x": str(x), "y": str(y),
                    "width": str(box_size), "height": str(box_size),
                    "rx": radius, "ry": radius,
                    "fill": fill_attr,
                })
            else:
                ET.SubElement(root, "rect", {
                    "x": str(x), "y": str(y),
                    "width": str(box_size), "height": str(box_size),
                    "fill": fill_attr,
                })

    if style.logo_path:
        logo_img = Image.open(style.logo_path).convert("RGBA")
        logo_size = int(total_size * style.logo_scale)
        logo_img = logo_img.resize((logo_size, logo_size), Image.LANCZOS)
        logo_x = (total_size - logo_size) // 2
        logo_y = (total_size - logo_size) // 2

        buf = io.BytesIO()
        logo_img.save(buf, format="PNG")
        b64 = base64.b64encode(buf.getvalue()).decode("utf-8")

        ET.SubElement(root, "image", {
            f"{{{xlink_ns}}}href": f"data:image/png;base64,{b64}",
            "x": str(logo_x),
            "y": str(logo_y),
            "width": str(logo_size),
            "height": str(logo_size),
        })

    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    tree.write(path, xml_declaration=True, encoding="utf-8")


def export_pdf(image: Image.Image, path: str):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.pdfgen import canvas

    buf = io.BytesIO()
    image.save(buf, format="PNG")
    buf.seek(0)

    c = canvas.Canvas(path, pagesize=A4)
    page_w, page_h = A4

    qr_size = min(page_w, page_h) * 0.6
    x = (page_w - qr_size) / 2
    y = (page_h - qr_size) / 2

    from reportlab.lib.utils import ImageReader
    img_reader = ImageReader(buf)
    c.drawImage(img_reader, x, y, width=qr_size, height=qr_size)
    c.save()
