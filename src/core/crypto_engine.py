"""Protección PDF AES-256 y selección jerárquica de la contraseña."""

import logging
import os
import secrets
import tempfile

from pypdf import PdfReader, PdfWriter
from pypdf.constants import UserAccessPermissions

# Bits reservados de ISO 32000 y permiso de impresión de baja resolución.
PDF_READ_ONLY_PERMISSION = UserAccessPermissions(0xFFFFF0C4)
FIRST_COLLISION_VERSION = 2


class MotorCifrado:
    """Motor para cifrar PDFs con protección por contraseña (AES-256)."""

    # RF-09/RF-10 — Protege el PDF con la clave jerárquica y devuelve éxito o fallo.
    def cifrar_pdf(self, input_path, output_path, password):
        """Escribe un PDF nuevo con AES-256 R6 sin reemplazar otro archivo."""
        try:
            clave = password.encode("utf-8", errors="strict")
        except (AttributeError, UnicodeError):
            return False
        if not clave or len(clave) > 127 or any(caracter in clave for caracter in (b"\0", b"\r", b"\n")):
            return False

        temporal = None
        try:
            if os.path.lexists(output_path):
                return False
            with open(input_path, "rb") as entrada:
                lector = PdfReader(entrada)
                if lector.is_encrypted:
                    return False
                escritor = PdfWriter(clone_from=lector)
                # R6 está definido en PDF 2.0. pypdf conserva la cabecera
                # del original al clonar, incluso cuando el origen es 1.3.
                escritor.pdf_header = "%PDF-2.0"
                escritor.encrypt(
                    user_password=clave,
                    owner_password=secrets.token_urlsafe(32),
                    permissions_flag=PDF_READ_ONLY_PERMISSION,
                    algorithm="AES-256",
                )
                with tempfile.NamedTemporaryFile(
                    mode="wb", dir=os.path.dirname(os.path.abspath(output_path)),
                    prefix=".docuzen-pdf-", suffix=".tmp", delete=False,
                ) as archivo:
                    temporal = archivo.name
                    escritor.write(archivo)
                    archivo.flush()
                    os.fsync(archivo.fileno())

            # Publica el resultado completo. Un destino que apareció mientras se
            # cifraba queda intacto, incluso cuando otro proceso eligió el nombre.
            os.link(temporal, output_path)
            return True
        except Exception:
            logging.getLogger(__name__).warning("No se pudo producir el PDF protegido.")
            return False
        finally:
            if temporal:
                try:
                    os.unlink(temporal)
                except OSError:
                    logging.getLogger(__name__).warning("No se pudo retirar el temporal PDF protegido.")

    def resolver_contrasena(self, workspace, semantic_policy, visual_policy):
        """
        Resuelve qué contraseña usar según la jerarquía criptográfica.
        Orden de prioridad:
        1. Contraseña de la política VISUAL (prioridad absoluta).
        2. Contraseña de la política SEMANTIC (si no hay coincidencia visual).
        3. Contraseña predeterminada del espacio de trabajo (alternativa).

        La regla específica REEMPLAZA la contraseña predeterminada del espacio.
        """
        # La política visual tiene prioridad absoluta.
        if visual_policy:
            password = visual_policy.get("password", "")
            if password:
                return {
                    "password": password,
                    "type": "VISUAL",
                    "policy_id": visual_policy.get("id"),
                    "source": f"Visual: {visual_policy.get('target', 'unknown')}",
                }

        # La política semántica ocupa el siguiente nivel.
        if semantic_policy:
            password = semantic_policy.get("password", "")
            if password:
                return {
                    "password": password,
                    "type": "SEMANTIC",
                    "policy_id": semantic_policy.get("id"),
                    "source": f"Semántico: {semantic_policy.get('target', 'unknown')}",
                }

        # Contraseña predeterminada del espacio de trabajo.
        if workspace:
            password = workspace.get("defaultPassword", "")
            if password:
                return {
                    "password": password,
                    "type": "DEFAULT",
                    "policy_id": None,
                    "source": f"Espacio: {workspace.get('name', 'unknown')}",
                }

        # No hay una contraseña disponible.
        return {
            "password": "",
            "type": "NONE",
            "policy_id": None,
            "source": "Sin contraseña",
        }

    def procesar_documento(self, file_path, workspace, semantic_policy, visual_policy, output_dir):
        """
        Ejecuta el flujo completo de cifrado de un documento.
        Devuelve un diccionario con los detalles del resultado.
        """
        # Resuelve la jerarquía de contraseñas.
        resolution = self.resolver_contrasena(workspace, semantic_policy, visual_policy)

        if not resolution["password"]:
            return {
                "success": False,
                "error": "No se encontró contraseña para aplicar",
                "resolution": resolution,
            }

        # Determina la ruta de salida.
        filename = os.path.basename(file_path)
        output_path = os.path.join(output_dir, filename)

        # Evita sobrescribir archivos existentes.
        output_path = self._evitar_colision(output_path)

        # Cifra el documento.
        success = self.cifrar_pdf(file_path, output_path, resolution["password"])

        return {
            "success": success,
            "output_path": output_path,
            "resolution": resolution,
            "encrypted_with": resolution["type"],
        }

    # RF-14 — Evita colisiones eligiendo la primera variante de nombre disponible.
    def _evitar_colision(self, file_path):
        """
        Prevent filename collisions by adding version suffix.
        e.g., doc1.pdf → doc1_v2.pdf → doc1_v3.pdf
        """
        if not os.path.exists(file_path):
            return file_path

        base, ext = os.path.splitext(file_path)
        version = FIRST_COLLISION_VERSION
        while os.path.exists(f"{base}_v{version}{ext}"):
            version += 1

        return f"{base}_v{version}{ext}"
