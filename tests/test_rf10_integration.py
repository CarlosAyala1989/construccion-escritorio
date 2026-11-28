from rf_test_support import RFTestCase, WORKSPACE, SEMANTIC, VISUAL
from src.core.crypto_engine import CryptoEngine
from src.core.ocr_engine import OCREngine
from src.core.vision_engine import VisionEngine
import cv2
import numpy as np


class RF10IntegrationTests(RFTestCase):
    def test_deteccion_opencv_y_ocr_resuelve_a_visual(self):
        image = np.random.default_rng(42).integers(0, 256, (80, 80), dtype=np.uint8)
        template = image[20:40, 30:50].copy()
        source = str(self.root / "pagina.png")
        self.assertTrue(cv2.imwrite(source, image))
        vision = VisionEngine()
        vision.templates = {VISUAL["target"]: {"image": template, "policy": VISUAL}}
        visual = vision.check_visual_policies(source)
        semantic = OCREngine().check_semantic_policies("RESERVADO", [SEMANTIC])
        self.assertEqual(visual, VISUAL)
        self.assertEqual(semantic, SEMANTIC)
        result = CryptoEngine().resolve_password(WORKSPACE, semantic, visual)
        self.assertEqual(result["password"], VISUAL["password"])
