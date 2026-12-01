from concurrent.futures import ThreadPoolExecutor

from pypdf import PdfReader, PdfWriter

from src.core.crypto_engine import MotorCifrado


def crear_pdf(ruta):
    escritor = PdfWriter()
    escritor.add_blank_page(width=240, height=300)
    escritor.add_blank_page(width=320, height=480)
    escritor.add_metadata({"/Title": "Fixture DocuZen", "/Author": "F15"})
    escritor.write(ruta)


def test_pdf_aes256_r6_conserva_paginas_y_metadatos(tmp_path):
    entrada, salida = tmp_path / "entrada.pdf", tmp_path / "salida.pdf"
    crear_pdf(entrada)
    huella_entrada = entrada.read_bytes()
    clave = "Ensayo F15 áñ東"
    assert MotorCifrado().cifrar_pdf(entrada, salida, clave)

    lector = PdfReader(salida)
    assert lector.pdf_header == "%PDF-2.0"
    cifrado = lector.trailer["/Encrypt"]
    assert (cifrado["/V"], cifrado["/R"], cifrado["/Length"]) == (5, 6, 256)
    assert cifrado["/CF"]["/StdCF"]["/CFM"] == "/AESV3"
    assert lector.decrypt("incorrecta") == 0
    assert lector.decrypt(clave.encode("utf8")) == 1  # Acceso de usuario.
    assert len(lector.pages) == 2
    assert lector.pages[1].mediabox.height == 480
    assert lector.metadata.title == "Fixture DocuZen"
    assert lector.metadata.author == "F15"
    assert entrada.read_bytes() == huella_entrada


def test_cifrado_concurrente_preserva_el_unico_resultado(tmp_path):
    entrada, salida = tmp_path / "entrada.pdf", tmp_path / "salida.pdf"
    crear_pdf(entrada)
    motor = MotorCifrado()
    with ThreadPoolExecutor(max_workers=2) as ejecutor:
        resultados = list(ejecutor.map(lambda _: motor.cifrar_pdf(entrada, salida, "Fixture F15"), range(2)))
    assert resultados.count(True) == 1
    assert len(PdfReader(salida, password="Fixture F15").pages) == 2
    assert not list(tmp_path.glob(".docuzen-pdf-*"))


def test_entrada_no_valida_falla_sin_publicar_ni_sobrescribir(tmp_path):
    entrada = tmp_path / "entrada.pdf"
    salida = tmp_path / "salida.pdf"
    crear_pdf(entrada)
    motor = MotorCifrado()
    for clave in ("", "a\nb", "á" * 64, "a\0b"):
        assert not motor.cifrar_pdf(entrada, salida, clave)
        assert not salida.exists()
    original = entrada.read_bytes()
    assert not motor.cifrar_pdf(entrada, entrada, "Fixture F15")
    assert entrada.read_bytes() == original
    assert motor.cifrar_pdf(entrada, salida, "Fixture F15")
    salida_protegida = salida.read_bytes()
    assert not motor.cifrar_pdf(entrada, salida, "Otra")
    assert salida.read_bytes() == salida_protegida
    assert not motor.cifrar_pdf(salida, tmp_path / "otro.pdf", "Otra")
    assert not list(tmp_path.glob(".docuzen-pdf-*"))
