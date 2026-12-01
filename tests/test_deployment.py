"""Built frontend + mounted API checks. Run `npm run build` before this suite."""
import atexit
import os
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest.mock import patch

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "backend"))
_bootstrap = tempfile.TemporaryDirectory()
atexit.register(_bootstrap.cleanup)
with patch.dict(os.environ, {"DATABASE_PATH": str(Path(_bootstrap.name) / "bootstrap.db")}):
    import db
    import main
    import serve
from fastapi.testclient import TestClient


class DeploymentTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.start_patch(patch.object(db, "DB_PATH", str(Path(self.directory.name) / "test.db")))
        self.start_patch(patch.dict(os.environ, {
            "APP_MODE": "demo", "LLM_BASE_URL": "", "LLM_MODEL": "", "LLM_API_KEY": "",
        }))
        self.start_patch(patch.object(main.rag, "recall", return_value=[]))
        self.start_patch(patch.object(main.rag, "remember", return_value=False))
        self.start_patch(patch.object(main.rag, "search", return_value=[]))
        self.start_patch(patch.object(main.voice, "_whisper_ready", return_value=False))
        db.init_db()
        self.client = TestClient(serve.app)
        self.addCleanup(self.client.close)

    def start_patch(self, item):
        self.addCleanup(item.stop)
        return item.start()

    def test_built_frontend_and_all_referenced_assets_are_served(self):
        self.assertTrue((serve.DIST_DIR / "index.html").is_file(), "Run npm ci and npm run build before the deployment tests")
        page = self.client.get("/")
        self.assertEqual(page.status_code, 200)
        self.assertIn("text/html", page.headers["content-type"])
        self.assertIn("Yash Shrivastava", page.text)
        assets = re.findall(r'(?:src|href)="(/assets/[^\"]+)"', page.text)
        self.assertGreaterEqual(len(assets), 2)
        for asset in assets:
            with self.subTest(asset=asset):
                response = self.client.get(asset)
                self.assertEqual(response.status_code, 200)
                self.assertGreater(len(response.content), 0)
                if asset.endswith(".js"):
                    self.assertIn("javascript", response.headers["content-type"])
                elif asset.endswith(".css"):
                    self.assertIn("text/css", response.headers["content-type"])

    def test_api_mount_legacy_urls_and_swagger(self):
        mounted = self.client.get("/api/health")
        self.assertEqual(mounted.status_code, 200)
        self.assertEqual(mounted.json(), self.client.get("/health").json())
        self.assertEqual(mounted.json()["app_mode"], "demo")
        self.assertFalse(mounted.json()["documents_enabled"])
        self.assertEqual(mounted.json()["auth_mode"], "sample-profiles")
        self.assertEqual(self.client.get("/api/docs").status_code, 200)
        schema = self.client.get("/api/openapi.json")
        self.assertEqual(schema.status_code, 200)
        self.assertIn("/chat", schema.json()["paths"])
        self.assertIn("/compute/emi", schema.json()["paths"])

    def test_unknown_paths_do_not_return_the_frontend_or_source_files(self):
        for path in ("/does-not-exist", "/api/does-not-exist", "/assets/does-not-exist.js", "/backend/main.py", "/backend/.env"):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 404)

    def test_missing_frontend_build_returns_actionable_error(self):
        with patch.object(serve, "DIST_DIR", Path(self.directory.name) / "missing-dist"):
            response = self.client.get("/")
        self.assertEqual(response.status_code, 503)
        self.assertIn("npm run build", response.json()["error"])

    def test_read_only_feature_endpoints_are_reachable_through_api(self):
        paths = (
            "/personas", "/skills", "/skills/route?q=loan", "/money/plan?user_id=3",
            "/risk/stress?user_id=3", "/assets?user_id=3", "/legacy?user_id=3",
            "/legacy/card?user_id=3", "/scheme/eligible?user_id=3", "/gullak?user_id=3",
            "/scam/alerts?user_id=3", "/chat/history?user_id=3", "/context?user_id=3",
            "/rag/search?q=savings", "/admin/analytics", "/admin/view/v_financial_health?user_id=3",
        )
        for path in paths:
            with self.subTest(path=path):
                response = self.client.get("/api" + path)
                self.assertEqual(response.status_code, 200, response.text)
                response.json()

    def test_calculation_chat_agent_and_demo_restriction_routes(self):
        emi = self.client.post("/api/compute/emi", json={"principal_paise": 10000000, "annual_rate_bps": 1200, "months": 12})
        self.assertEqual(emi.status_code, 200)
        self.assertEqual(emi.json()["emi_paise"], 888488)
        for agent in ("advisor", "risk", "asset", "scheme", "scam", "legacy", "general"):
            with self.subTest(agent=agent):
                response = self.client.post("/api/agent/" + agent, json={"user_id": 3, "text": "Hello", "language": "en"})
                self.assertEqual(response.status_code, 200, response.text)
                self.assertIn("reply", response.json())
        self.assertEqual(self.client.post("/api/agent/unknown", json={"user_id": 3, "text": "Hello"}).status_code, 404)
        for language in ("en", "hi"):
            response = self.client.post("/api/chat", json={"user_id": 3, "text": "Hello", "language": language})
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json()["language"], language)
        self.assertEqual(self.client.post("/api/scam/check", json={"user_id": 3, "sms_text": "Share your OTP to win a prize"}).status_code, 200)
        self.assertEqual(self.client.post("/api/gullak", json={"user_id": 3, "amount_paise": 5000}).status_code, 200)
        self.assertEqual(self.client.post("/api/auth/logout").status_code, 200)
        self.assertEqual(self.client.post("/api/auth/start", json={"identifier": "fictional@example.invalid"}).status_code, 403)
        self.assertEqual(self.client.get("/api/documents?user_id=3").status_code, 403)

    def test_hindi_loan_preserves_explicit_rate_and_tenure(self):
        response = self.client.post("/api/chat", json={
            "user_id": 3, "text": "EMI for a 100000 rupee loan at 10% for 24 months", "language": "hi",
        })
        self.assertEqual(response.status_code, 200)
        reply = response.json()["reply"]
        self.assertIn("10%", reply)
        self.assertIn("24", reply)
        self.assertIn("ब्याज", reply)
        self.assertEqual(response.json()["status"], "delivered")

    def test_voice_routes_handle_optional_runtime_results(self):
        with patch.object(main.voice, "transcribe", return_value={"text": "sample", "language": "en"}):
            response = self.client.post("/api/voice/transcribe", data={"language": "en"}, files={"audio": ("clip.webm", b"sample", "audio/webm")})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["text"], "sample")
        with patch.object(main.voice, "synthesize", return_value={"error": "Optional voice model is unavailable"}):
            response = self.client.post("/api/voice/speak", json={"text": "sample", "language": "en"})
        self.assertEqual(response.status_code, 503)
        self.assertIn("unavailable", response.json()["error"])


if __name__ == "__main__":
    unittest.main()
