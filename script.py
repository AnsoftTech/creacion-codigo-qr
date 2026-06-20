# importa las bibliotecas necesarias
import qrcode

# Función para generar un código QR y guardarlo localmente


def generate_qr_code(data, filename):
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    img.save(filename)


# Uso de la función para generar un código QR y guardarlo localmente
data_to_encode = "https://www.linkedin.com/in/abeluzrivera/"
qr_code_filename = "codigo_qr.png"

generate_qr_code(data_to_encode, qr_code_filename)

print("Código QR generado y guardado localmente en:", qr_code_filename)
