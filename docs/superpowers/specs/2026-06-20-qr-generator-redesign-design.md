# QR Generator Redesign — Design Spec

## Overview

Redesign the existing single-file QR generator (`script.py`) into a modular, interactive, and visually customizable QR code generator. The tool works both as a Python library (importable package) and as an interactive CLI that guides users step by step.

## Goals

- Dynamic QR generation with multiple content types
- Full visual customization (colors, gradients, module shapes, centered logo)
- Multiple export formats (PNG, SVG, PDF)
- Interactive CLI that asks the user for all parameters
- Clean API for programmatic use by other developers
- Community-friendly: easy to understand, contribute, and extend

## Project Structure

```
creacion-codigo-qr/
├── qr_generator/
│   ├── __init__.py          # Public API exports
│   ├── core.py              # QRGenerator main class
│   ├── content.py           # Content types (URL, Text, vCard, WiFi)
│   ├── styles.py            # Visual customization (QRStyle dataclass)
│   └── exporters.py         # Export to PNG, SVG, PDF
├── cli.py                   # Interactive CLI entry point
├── requirements.txt         # Dependencies
├── .gitignore
├── LICENSE
└── README.md
```

## Content Types (`content.py`)

Each content type is a dataclass with an `encode() -> str` method that returns the string to embed in the QR code.

### URLContent

- Fields: `url: str`
- Validation: prepends `https://` if no scheme present
- `encode()` returns the URL string

### TextContent

- Fields: `text: str`
- No transformation
- `encode()` returns the text as-is

### VCardContent

- Fields: `name: str` (required), `phone: str | None`, `email: str | None`, `organization: str | None`, `title: str | None`, `website: str | None`
- `encode()` returns vCard 3.0 formatted string:
  ```
  BEGIN:VCARD
  VERSION:3.0
  FN:{name}
  TEL:{phone}
  EMAIL:{email}
  ORG:{organization}
  TITLE:{title}
  URL:{website}
  END:VCARD
  ```
- Omits fields that are None

### WiFiContent

- Fields: `ssid: str`, `password: str`, `security: str` (WPA/WEP/nopass, default WPA)
- `encode()` returns: `WIFI:T:{security};S:{ssid};P:{password};;`
- If security is "nopass", password is omitted

## Visual Styles (`styles.py`)

A `QRStyle` dataclass with all visual configuration:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `fill_color` | `str` | `"black"` | QR module color (name, hex, or RGB) |
| `back_color` | `str` | `"white"` | Background color |
| `gradient` | `dict \| None` | `None` | `{start_color, end_color, direction}` where direction is horizontal/vertical/diagonal |
| `module_shape` | `str` | `"square"` | Module shape: square, circle, rounded |
| `logo_path` | `str \| None` | `None` | Path to logo image to center on QR |
| `logo_scale` | `float` | `0.3` | Logo size as fraction of QR size (0.1–0.4) |
| `box_size` | `int` | `10` | Pixel size of each QR module |
| `border` | `int` | `4` | Border width in modules |

### Logo overlay logic

1. Open the logo image with Pillow
2. Resize to `logo_scale` proportion of the QR image
3. Calculate center position
4. Paste logo onto QR image (with alpha channel support for transparency)
5. Error correction is always HIGH to compensate for covered area

### Gradient logic

1. Generate QR with a solid fill color first
2. Create a gradient image matching the QR dimensions
3. Apply the gradient as a mask: QR modules get gradient colors, background stays unchanged
4. Supports horizontal (left-to-right), vertical (top-to-bottom), and diagonal directions

### Module shapes

- **square**: Default QR appearance, no modification needed
- **circle**: Each module is drawn as a circle inscribed in its cell
- **rounded**: Each module is a rounded rectangle with corner radius

## Exporters (`exporters.py`)

Three export functions, each receives a Pillow `Image` and output path:

### export_png(image, path)

- Direct `image.save()` with PNG format
- Native Pillow output, no extra dependencies

### export_svg(image, path)

- Converts the Pillow Image to SVG by re-rendering the QR matrix data as SVG `<rect>` or `<circle>` elements depending on module shape
- Gradient is applied via SVG `<linearGradient>` or `<radialGradient>` definitions
- If logo is present, embeds it as a base64 `<image>` element centered in the SVG
- Note: SVG export receives both the Pillow image and the QR matrix data so it can reconstruct the QR as native vector elements rather than embedding a raster image

### export_pdf(image, path)

- Uses `reportlab` to create a PDF document
- Centers the QR image on the page
- Page size: A4

## Core (`core.py`)

### QRGenerator class

```python
class QRGenerator:
    def __init__(self, content, style=None):
        # content: any content type instance (URLContent, etc.)
        # style: QRStyle instance (defaults to QRStyle() if None)

    def generate(self, output_path):
        # 1. Call content.encode() to get data string
        # 2. Create qrcode.QRCode with error_correction=HIGH
        # 3. Generate base image
        # 4. Apply module shapes if not square
        # 5. Apply gradient if configured
        # 6. Overlay logo if configured
        # 7. Detect format from file extension
        # 8. Call appropriate exporter
        # 9. Return output_path
```

### Public API (`__init__.py`)

```python
from qr_generator.core import QRGenerator
from qr_generator.content import URLContent, TextContent, VCardContent, WiFiContent
from qr_generator.styles import QRStyle
```

Usage example:

```python
from qr_generator import QRGenerator, URLContent, QRStyle

qr = QRGenerator(
    content=URLContent("https://linkedin.com/in/abeluzrivera/"),
    style=QRStyle(fill_color="#1A73E8", logo_path="logo.png")
)
qr.generate("mi_qr.png")
```

## Interactive CLI (`cli.py`)

Entry point: `python cli.py`

### Flow

```
═══════════════════════════════════════
   Generador de Codigos QR
═══════════════════════════════════════

[1] Tipo de contenido
    1. URL
    2. Texto
    3. Contacto (vCard)
    4. WiFi
    > _

[2] Datos
    (Questions specific to chosen content type)

[3] Personalizacion visual
    Color del QR (enter para negro): _
    Color de fondo (enter para blanco): _
    Usar gradiente? (s/n): _
    Forma de modulos (1=cuadrado, 2=circulo, 3=redondeado): _
    Ruta al logo/imagen central (enter para omitir): _
    Tamano del logo en % (enter para 30): _

[4] Exportacion
    Formato (1=png, 2=svg, 3=pdf): _
    Nombre del archivo (enter para 'codigo_qr'): _

✓ QR generado: {filename}
```

### Input validation

- URL: must be non-empty, auto-prepends https:// if missing scheme
- vCard name: required, all other fields optional
- WiFi SSID: required, password required unless security is "nopass"
- Logo path: must exist on filesystem if provided
- Logo scale: must be between 10 and 40 (percent)
- Colors: validated as known color name or valid hex format
- Menu choices: must be valid option number

### Error handling

- Invalid input shows a clear message and re-prompts
- File write errors show the error and suggest checking permissions
- Missing logo file shows "File not found" and re-prompts

## Dependencies

```
qrcode[pil]>=7.4
Pillow>=10.0
reportlab>=4.0
```

- `qrcode[pil]` — QR code generation with Pillow image support
- `Pillow` — Image manipulation (logo overlay, shapes, gradients)
- `reportlab` — PDF export

## Error Correction

Fixed at `ERROR_CORRECT_H` (HIGH, 30% recovery). This is required because:
- Logo overlay covers the center of the QR, destroying data modules
- HIGH correction ensures the QR remains scannable even with up to 30% coverage
- `logo_scale` is capped at 0.4 to stay within safe limits

## Out of Scope

- Web interface or API server
- Docker container
- PyPI package publishing
- QR code reading/decoding
- Animated QR codes
- Batch generation from CSV/file
