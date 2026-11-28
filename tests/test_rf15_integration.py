from rf_test_support import RFTestCase, PdfReader
from src.sync.cloud_uploader import CloudUploader
from PyPDF2 import PdfWriter
from PyPDF2.generic import DecodedStreamObject, NameObject


class RF15IntegrationTests(RFTestCase):
    def test_comprime_stream_repetitivo_y_conserva_paginas(self):
        writer = PdfWriter()
        page = writer.add_blank_page(width=200, height=200)
        stream = DecodedStreamObject()
        stream.set_data(b"0 0 m 100 100 l S\n" * 10000)
        page[NameObject("/Contents")] = writer._add_object(stream)
        source, destination = self.root / "grande.pdf", self.root / "comprimido.pdf"
        with source.open("wb") as output:
            writer.write(output)
        self.assertTrue(CloudUploader().compress_pdf(str(source), str(destination)))
        self.assertLess(destination.stat().st_size, source.stat().st_size)
        self.assertEqual(len(PdfReader(destination).pages), 1)
