# Generador de Codigos QR

Generador de codigos QR personalizable con soporte para multiples tipos de contenido, estilos visuales y formatos de exportacion. Funciona como **CLI interactiva** y como **biblioteca Python** importable.

<p align="center">
  <img src="examples/basic.png" width="200" alt="QR basico">
  <img src="examples/circle_blue.png" width="200" alt="QR circular azul">
  <img src="examples/gradient.png" width="200" alt="QR con gradiente">
</p>

## Caracteristicas

- **4 tipos de contenido:** URL, texto libre, contacto (vCard), WiFi
- **Personalizacion visual:** colores, gradientes, formas de modulos (cuadrado, circulo, redondeado)
- **Logo central:** superpone una imagen/logo en el centro del QR
- **3 formatos de exportacion:** PNG, SVG, PDF
- **CLI interactiva:** guia paso a paso para generar QR sin escribir codigo
- **API programatica:** importable en cualquier proyecto Python

## Instalacion

```bash
git clone https://github.com/ansofttech/creacion-codigo-qr.git
cd creacion-codigo-qr
pip install -r requirements.txt
```

## Uso

### CLI interactiva

```bash
python cli.py
```

La CLI te guia paso a paso:

```
═════════════════════════════════════════════
      Generador de Codigos QR
═════════════════════════════════════════════

[1] Tipo de contenido
    1. URL
    2. Texto
    3. Contacto (vCard)
    4. WiFi
  Elige una opcion (enter para 1):

[2] Datos
  URL: https://mi-sitio.com

[3] Personalizacion visual
  Color del QR (enter para black): #1A73E8
  Color de fondo (enter para white):
  Usar gradiente? (s/n, enter para n):
  Forma de los modulos (1=Cuadrado, 2=Circulo, 3=Redondeado):
  Agregar logo/imagen al centro? (s/n, enter para n):

[4] Exportacion
  Formato de salida (1=PNG, 2=SVG, 3=PDF):
  Nombre del archivo (enter para 'codigo_qr'):

  QR generado: codigo_qr.png
```

### Como biblioteca Python

#### QR basico

```python
from qr_generator import QRGenerator, URLContent

qr = QRGenerator(content=URLContent("https://mi-sitio.com"))
qr.generate("mi_qr.png")
```

#### QR con estilo personalizado

```python
from qr_generator import QRGenerator, URLContent, QRStyle

qr = QRGenerator(
    content=URLContent("https://mi-sitio.com"),
    style=QRStyle(
        fill_color="#1A73E8",
        module_shape="circle",
        logo_path="mi_logo.png",
        logo_scale=0.3,
    )
)
qr.generate("mi_qr.png")
```

#### QR con gradiente

```python
from qr_generator import QRGenerator, URLContent, QRStyle

qr = QRGenerator(
    content=URLContent("https://mi-sitio.com"),
    style=QRStyle(
        gradient={
            "start_color": "#FF0000",
            "end_color": "#0000FF",
            "direction": "diagonal",  # horizontal, vertical, diagonal
        },
        module_shape="rounded",
    )
)
qr.generate("mi_qr.png")
```

#### Contacto (vCard)

```python
from qr_generator import QRGenerator, VCardContent

qr = QRGenerator(
    content=VCardContent(
        name="Pedro Rivera",
        phone="+1234567890",
        email="pedro@ejemplo.com",
        organization="Mi Empresa",
    )
)
qr.generate("contacto.png")
```

#### WiFi

```python
from qr_generator import QRGenerator, WiFiContent

qr = QRGenerator(
    content=WiFiContent(
        ssid="MiRedWiFi",
        password="mi_contrasena",
        security="WPA",  # WPA, WEP, nopass
    )
)
qr.generate("wifi.png")
```

#### Exportar a SVG o PDF

```python
qr.generate("mi_qr.svg")  # Formato SVG vectorial
qr.generate("mi_qr.pdf")  # Formato PDF para impresion
```

## Opciones de personalizacion

| Parametro | Valores | Default | Descripcion |
|-----------|---------|---------|-------------|
| `fill_color` | Nombre, hex (`#FF5733`), RGB | `"black"` | Color de los modulos del QR |
| `back_color` | Nombre, hex, RGB | `"white"` | Color de fondo |
| `gradient` | `{start_color, end_color, direction}` | `None` | Gradiente de color |
| `module_shape` | `"square"`, `"circle"`, `"rounded"` | `"square"` | Forma de cada modulo |
| `logo_path` | Ruta a imagen | `None` | Logo centrado sobre el QR |
| `logo_scale` | `0.1` a `0.4` | `0.3` | Tamano del logo (proporcion) |
| `box_size` | Entero positivo | `10` | Pixeles por modulo |
| `border` | Entero positivo | `1` | Borde en modulos |

## Estructura del proyecto

```
creacion-codigo-qr/
├── qr_generator/
│   ├── __init__.py      # API publica
│   ├── core.py          # Clase QRGenerator
│   ├── content.py       # Tipos de contenido
│   ├── styles.py        # Estilos visuales
│   └── exporters.py     # Exportadores PNG/SVG/PDF
├── cli.py               # CLI interactiva
├── requirements.txt     # Dependencias
├── LICENSE
└── README.md
```

## Dependencias

- [qrcode](https://github.com/lincolnloop/python-qrcode) — Generacion de codigos QR
- [Pillow](https://python-pillow.org/) — Manipulacion de imagenes
- [ReportLab](https://www.reportlab.com/) — Exportacion a PDF

## Licencia

Este proyecto esta bajo la licencia MIT. Ver el archivo [LICENSE](LICENSE) para mas detalles.
