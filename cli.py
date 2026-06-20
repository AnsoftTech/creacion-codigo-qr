import os
import sys

from qr_generator import QRGenerator, URLContent, TextContent, VCardContent, WiFiContent, QRStyle


def print_header():
    print()
    print("=" * 45)
    print("      Generador de Codigos QR")
    print("=" * 45)
    print()


def ask_choice(prompt: str, options: list[str], default: int = 1) -> int:
    for i, option in enumerate(options, 1):
        print(f"    {i}. {option}")
    while True:
        raw = input(f"  {prompt} (enter para {default}): ").strip()
        if not raw:
            return default
        try:
            choice = int(raw)
            if 1 <= choice <= len(options):
                return choice
        except ValueError:
            pass
        print(f"    Opcion invalida. Elige entre 1 y {len(options)}.")


def ask_input(prompt: str, default: str = "", required: bool = False) -> str:
    suffix = f" (enter para '{default}')" if default else ""
    while True:
        raw = input(f"  {prompt}{suffix}: ").strip()
        if raw:
            return raw
        if default:
            return default
        if required:
            print("    Este campo es obligatorio.")
        else:
            return ""


def ask_yes_no(prompt: str, default: bool = False) -> bool:
    default_str = "s" if default else "n"
    raw = input(f"  {prompt} (s/n, enter para {default_str}): ").strip().lower()
    if not raw:
        return default
    return raw in ("s", "si", "sí", "y", "yes")


def ask_color(prompt: str, default: str) -> str:
    raw = input(f"  {prompt} (enter para {default}): ").strip()
    return raw if raw else default


def collect_content():
    print("[1] Tipo de contenido")
    content_type = ask_choice(
        "Elige una opcion",
        ["URL", "Texto", "Contacto (vCard)", "WiFi"],
    )
    print()

    print("[2] Datos")
    if content_type == 1:
        url = ask_input("URL", required=True)
        return URLContent(url)

    elif content_type == 2:
        text = ask_input("Texto", required=True)
        return TextContent(text)

    elif content_type == 3:
        name = ask_input("Nombre", required=True)
        phone = ask_input("Telefono (opcional)")
        email = ask_input("Email (opcional)")
        org = ask_input("Organizacion (opcional)")
        title = ask_input("Cargo (opcional)")
        website = ask_input("Sitio web (opcional)")
        return VCardContent(
            name=name,
            phone=phone or None,
            email=email or None,
            organization=org or None,
            title=title or None,
            website=website or None,
        )

    else:
        ssid = ask_input("Nombre de red (SSID)", required=True)
        security = ask_choice(
            "Tipo de seguridad",
            ["WPA", "WEP", "Abierta (sin contrasena)"],
        )
        security_map = {1: "WPA", 2: "WEP", 3: "nopass"}
        sec = security_map[security]
        password = ""
        if sec != "nopass":
            password = ask_input("Contrasena", required=True)
        return WiFiContent(ssid=ssid, password=password, security=sec)


def collect_style() -> QRStyle:
    print()
    print("[3] Personalizacion visual")

    fill_color = ask_color("Color del QR", "black")
    back_color = ask_color("Color de fondo", "white")

    gradient = None
    if ask_yes_no("Usar gradiente?"):
        start_color = ask_color("Color inicial del gradiente", fill_color)
        end_color = ask_color("Color final del gradiente", "#0066FF")
        direction = ask_choice(
            "Direccion del gradiente",
            ["Horizontal", "Vertical", "Diagonal"],
        )
        direction_map = {1: "horizontal", 2: "vertical", 3: "diagonal"}
        gradient = {
            "start_color": start_color,
            "end_color": end_color,
            "direction": direction_map[direction],
        }

    shape = ask_choice(
        "Forma de los modulos",
        ["Cuadrado", "Circulo", "Redondeado"],
    )
    shape_map = {1: "square", 2: "circle", 3: "rounded"}

    logo_path = None
    logo_scale = 0.3
    if ask_yes_no("Agregar logo/imagen al centro?"):
        while True:
            path = ask_input("Ruta al archivo de imagen", required=True)
            if os.path.isfile(path):
                logo_path = path
                break
            print(f"    Archivo no encontrado: {path}")

        scale_input = ask_input("Tamano del logo en % (10-40)", default="30")
        try:
            scale_val = int(scale_input)
            if 10 <= scale_val <= 40:
                logo_scale = scale_val / 100
            else:
                print("    Valor fuera de rango. Usando 30%.")
        except ValueError:
            print("    Valor invalido. Usando 30%.")

    return QRStyle(
        fill_color=fill_color,
        back_color=back_color,
        gradient=gradient,
        module_shape=shape_map[shape],
        logo_path=logo_path,
        logo_scale=logo_scale,
    )


def collect_export() -> tuple[str, str]:
    print()
    print("[4] Exportacion")

    fmt = ask_choice("Formato de salida", ["PNG", "SVG", "PDF"])
    ext_map = {1: "png", 2: "svg", 3: "pdf"}
    ext = ext_map[fmt]

    filename = ask_input("Nombre del archivo", default="codigo_qr")
    if filename.endswith(f".{ext}"):
        return ext, filename
    return ext, f"{filename}.{ext}"


def main():
    print_header()

    try:
        content = collect_content()
        style = collect_style()
        ext, filename = collect_export()

        print()
        print("  Generando codigo QR...")

        qr = QRGenerator(content=content, style=style)
        output = qr.generate(filename)

        print(f"  QR generado: {output}")
        print()

    except KeyboardInterrupt:
        print("\n\n  Cancelado por el usuario.")
        sys.exit(0)
    except Exception as e:
        print(f"\n  Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
