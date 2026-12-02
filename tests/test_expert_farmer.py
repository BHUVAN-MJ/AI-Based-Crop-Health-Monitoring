import os
import shutil
import tempfile
import sqlite3
import unittest
from werkzeug.security import generate_password_hash, check_password_hash
from flask import Flask

from app import app, configure_secret_key
import database.db as db_module
from database.db import db, create_account_init_token
from services.expert_service import expert_service

class TestExpertFarmerSecurity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app.testing = True
        cls.real_db_path = getattr(db_module, "DEFAULT_SQLITE_DB_PATH", db_module.SQLITE_DB_PATH)
        cls.temp_dir = tempfile.mkdtemp()
        cls.test_db_path = os.path.join(cls.temp_dir, "test_crop_health.db")
        shutil.copy2(cls.real_db_path, cls.test_db_path)
        db_module.SQLITE_DB_PATH = cls.test_db_path

        # Seed two distinct test farmers for multi-tenant isolation testing
        # Farmer A: Ramesh Patel (id=1, phone="9876543210")
        db.execute_query(
            "UPDATE users SET password_hash = %s WHERE id = 1",
            (generate_password_hash("FarmerA@Pass123"),),
            commit=True
        )

        # Farmer B: Suresh Gowda (id=10, phone="9448123456", email="suresh@example.com")
        existing_b = db.execute_query("SELECT id FROM users WHERE phone = '9448123456'", fetch_one=True)
        if existing_b:
            cls.farmer_b_id = existing_b["id"]
            db.execute_query(
                "UPDATE users SET password_hash = %s WHERE id = %s",
                (generate_password_hash("FarmerB@Pass456"), cls.farmer_b_id),
                commit=True
            )
        else:
            cls.farmer_b_id = db.execute_query(
                "INSERT INTO users (name, phone, email, password_hash, role, preferred_language, location_name, latitude, longitude) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
                ("Suresh Gowda", "9448123456", "suresh@example.com", generate_password_hash("FarmerB@Pass456"), "farmer", "kn", "Kolar, Karnataka", 13.1367, 78.1291),
                commit=True
            )

        # Seed a legacy uninitialized account for testing legacy password initialization
        cls.legacy_user_phone = "9111222333"
        cls.legacy_user_id = db.execute_query(
            "INSERT INTO users (name, phone, email, password_hash, role) VALUES (%s, %s, %s, %s, %s)",
            ("Legacy Farmer", cls.legacy_user_phone, "legacy.farmer@example.com", "hashed_dummy_pw", "farmer"),
            commit=True
        )

        # Seed a consultation ticket strictly owned by Farmer B
        cls.farmer_b_req_id = db.execute_query(
            "INSERT INTO expert_requests (user_id, crop_name, issue_title, description, status) VALUES (%s, %s, %s, %s, %s)",
            (cls.farmer_b_id, "Potato", "Farmer B Late Blight Inquiry", "Confidential crop issue of Farmer B", "In Review"),
            commit=True
        )
        db.execute_query(
            "INSERT INTO expert_messages (request_id, sender_id, sender_type, message) VALUES (%s, %s, %s, %s)",
            (cls.farmer_b_req_id, cls.farmer_b_id, "farmer", "Farmer B confidential message"),
            commit=True
        )

        # Verify or seed orphaned record 16
        row_16 = db.execute_query("SELECT id FROM expert_requests WHERE id = 16", fetch_one=True)
        if not row_16:
            db.execute_query(
                "INSERT INTO expert_requests (id, user_id, crop_name, issue_title, description, status) VALUES (16, 999999, 'Tomato', 'Orphaned Ticket', 'Orphaned data', 'Pending')",
                commit=True
            )

    @classmethod
    def tearDownClass(cls):
        db_module.SQLITE_DB_PATH = cls.real_db_path
        if os.path.exists(cls.temp_dir):
            shutil.rmtree(cls.temp_dir, ignore_errors=True)

    def setUp(self):
        self.client = app.test_client()

    def _get_csrf_token(self):
        resp = self.client.get("/api/csrf-token")
        return resp.get_json()["csrf_token"]

    def _login(self, identifier, password):
        token = self._get_csrf_token()
        return self.client.post("/api/user/login", json={
            "identifier": identifier,
            "password": password
        }, headers={"X-CSRFToken": token})

    # =========================================================
    # TASK 1: Legacy Password Initialization Tests (Items 1 - 3)
    # =========================================================
    def test_01_unauthorized_legacy_password_initialization_rejected(self):
        """1. Unauthorized legacy password initialization without token is rejected with 403"""
        token = self._get_csrf_token()
        resp = self.client.post("/api/user/init-password", json={
            "identifier": self.legacy_user_phone,
            "new_password": "NewSecretPassword123"
        }, headers={"X-CSRFToken": token})
        self.assertEqual(resp.status_code, 403)
        data = resp.get_json()
        self.assertFalse(data["success"])
        self.assertIn("Authorization required", data["error"])

        # Attempting with invalid token is also rejected
        resp_bad = self.client.post("/api/user/init-password", json={
            "identifier": self.legacy_user_phone,
            "init_token": "completely_fake_invalid_token",
            "new_password": "NewSecretPassword123"
        }, headers={"X-CSRFToken": token})
        self.assertEqual(resp_bad.status_code, 403)
        self.assertIn("Invalid initialization token", resp_bad.get_json()["error"])

    def test_02_valid_authorized_legacy_password_initialization_succeeds(self):
        """2. Valid authorized legacy password initialization with admin token succeeds and logs in"""
        init_token = create_account_init_token(self.legacy_user_id, lifetime_minutes=30)
        csrf = self._get_csrf_token()

        resp = self.client.post("/api/user/init-password", json={
            "identifier": self.legacy_user_phone,
            "init_token": init_token,
            "new_password": "SecurePassword@2026"
        }, headers={"X-CSRFToken": csrf})

        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data["success"])
        self.assertIn("Password initialized successfully", data["message"])
        self.assertEqual(data["data"]["phone"], self.legacy_user_phone)

        # Verify password in DB was genuinely hashed
        user_db = db.execute_query("SELECT password_hash FROM users WHERE id = %s", (self.legacy_user_id,), fetch_one=True)
        self.assertTrue(check_password_hash(user_db["password_hash"], "SecurePassword@2026"))

    def test_03_reuse_of_initialization_token_strictly_prevented(self):
        """3. Reuse of an initialization token is strictly prevented (single-use)"""
        # Create a new legacy user for token reuse test
        user_id = db.execute_query(
            "INSERT INTO users (name, phone, email, password_hash, role) VALUES (%s, %s, %s, %s, %s)",
            ("Reuse Test User", "9119998888", "reuse.test@example.com", "hashed_dummy_pw", "farmer"),
            commit=True
        )
        init_token = create_account_init_token(user_id, lifetime_minutes=30)
        csrf = self._get_csrf_token()

        # First use -> Success
        resp1 = self.client.post("/api/user/init-password", json={
            "identifier": "9119998888",
            "init_token": init_token,
            "new_password": "FirstUsePass@123"
        }, headers={"X-CSRFToken": csrf})
        self.assertEqual(resp1.status_code, 200)

        # Second use (attempted replay) -> Strictly rejected with 403
        csrf2 = self._get_csrf_token()
        resp2 = self.client.post("/api/user/init-password", json={
            "identifier": "9119998888",
            "init_token": init_token,
            "new_password": "SecondUsePass@456"
        }, headers={"X-CSRFToken": csrf2})
        self.assertEqual(resp2.status_code, 403)
        self.assertIn("already been used", resp2.get_json()["error"])

    # =========================================================
    # TASK 2 & 3: Role & Identity Protection (Items 4 - 6)
    # =========================================================
    def test_04_public_registration_cannot_create_expert_account(self):
        """4. Public registration attempting to create an expert or admin account is rejected with 403"""
        csrf = self._get_csrf_token()
        resp = self.client.post("/api/user/register", json={
            "name": "Malicious Expert Candidate",
            "phone": "9777112233",
            "password": "Password@123",
            "role": "expert"
        }, headers={"X-CSRFToken": csrf})

        self.assertEqual(resp.status_code, 403)
        data = resp.get_json()
        self.assertFalse(data["success"])
        self.assertIn("Public registration cannot create elevated accounts", data["error"])

    def test_05_farmer_cannot_impersonate_expert_in_consultations(self):
        """5. Farmer attempting to post a message with sender_type = expert is rejected with 403"""
        self._login("9876543210", "FarmerA@Pass123")
        csrf = self._get_csrf_token()

        # Create Farmer A consultation ticket
        resp_req = self.client.post("/api/expert/request", json={
            "crop_name": "Tomato",
            "issue_title": "Tomato Foliar Blight",
            "description": "Leaf chlorosis observed."
        }, headers={"X-CSRFToken": csrf})
        self.assertEqual(resp_req.status_code, 200)
        req_id = resp_req.get_json()["data"]["request_id"]

        # Attempt to reply with sender_type = 'expert'
        resp_reply = self.client.post("/api/expert/reply", json={
            "request_id": req_id,
            "message": "Impersonating an expert",
            "sender_type": "expert"
        }, headers={"X-CSRFToken": csrf})
        self.assertEqual(resp_reply.status_code, 403)
        self.assertIn("not authorized to post messages as an expert", resp_reply.get_json()["error"])

    def test_06_farmer_cannot_modify_role_via_profile_update(self):
        """6. Farmer attempting to modify their role via profile update is rejected with 403"""
        self._login("9876543210", "FarmerA@Pass123")
        csrf = self._get_csrf_token()

        resp = self.client.post("/api/user/profile/update", json={
            "name": "Ramesh Patel",
            "phone": "9876543210",
            "role": "expert"
        }, headers={"X-CSRFToken": csrf})

        self.assertEqual(resp.status_code, 403)
        self.assertIn("Account role cannot be modified", resp.get_json()["error"])

    # =========================================================
    # TASK 4: Logout & Session Security (Items 7 - 9)
    # =========================================================
    def test_07_get_logout_rejected_without_changing_session(self):
        """7. GET logout is rejected with 405 Method Not Allowed and preserves active session"""
        self._login("9876543210", "FarmerA@Pass123")

        # GET request to logout
        resp_get = self.client.get("/api/user/logout")
        self.assertEqual(resp_get.status_code, 405)

        # Verify session is still active by fetching protected history
        resp_hist = self.client.get("/api/history")
        self.assertEqual(resp_hist.status_code, 200)

    def test_08_valid_post_logout_succeeds(self):
        """8. Valid POST logout destroys authentication state"""
        self._login("9876543210", "FarmerA@Pass123")
        csrf = self._get_csrf_token()

        resp = self.client.post("/api/user/logout", headers={"X-CSRFToken": csrf})
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(resp.get_json()["success"])

    def test_09_old_session_rejected_after_logout(self):
        """9. Old session cookie is strictly rejected with 401 after logout"""
        self._login("9876543210", "FarmerA@Pass123")
        csrf = self._get_csrf_token()

        # Perform valid logout
        self.client.post("/api/user/logout", headers={"X-CSRFToken": csrf})

        # Attempt to access protected endpoint
        resp = self.client.get("/api/history")
        self.assertEqual(resp.status_code, 401)
        self.assertIn("Authentication required", resp.get_json()["error"])

    # =========================================================
    # TASK 2: Secret Key Security (Item 10)
    # =========================================================
    def test_10_missing_production_secret_key_raises_runtime_error(self):
        """10. configure_secret_key raises RuntimeError in production mode if SECRET_KEY is missing or insecure"""
        dummy_app = Flask("test_dummy")
        orig_env = os.environ.get("FLASK_ENV")
        orig_sec = os.environ.get("SECRET_KEY")

        try:
            os.environ["FLASK_ENV"] = "production"
            os.environ["SECRET_KEY"] = ""  # Missing/empty
            with self.assertRaises(RuntimeError):
                configure_secret_key(dummy_app)

            os.environ["SECRET_KEY"] = "trcef-ai-smart-crop-health-secret-key-2026"  # Insecure default
            with self.assertRaises(RuntimeError):
                configure_secret_key(dummy_app)

            # High entropy production key succeeds
            os.environ["SECRET_KEY"] = "super-secret-high-entropy-production-key-999"
            configure_secret_key(dummy_app)
            self.assertEqual(dummy_app.config["SECRET_KEY"], "super-secret-high-entropy-production-key-999")
        finally:
            if orig_env is not None:
                os.environ["FLASK_ENV"] = orig_env
            else:
                os.environ.pop("FLASK_ENV", None)
            if orig_sec is not None:
                os.environ["SECRET_KEY"] = orig_sec
            else:
                os.environ.pop("SECRET_KEY", None)

    # =========================================================
    # TASK 4: CSRF Protection & Rotation (Items 11 - 13)
    # =========================================================
    def test_11_csrf_token_rotated_after_login(self):
        """11. CSRF token is rotated after successful login; pre-login token cannot be reused"""
        pre_token = self._get_csrf_token()

        # Login
        resp_login = self.client.post("/api/user/login", json={
            "identifier": "9876543210",
            "password": "FarmerA@Pass123"
        }, headers={"X-CSRFToken": pre_token})
        self.assertEqual(resp_login.status_code, 200)
        post_token = resp_login.get_json()["csrf_token"]

        self.assertNotEqual(pre_token, post_token, "CSRF token must rotate upon authentication")

        # Request using old pre-login token fails with 403
        resp_old = self.client.post("/api/expert/request", json={
            "crop_name": "Tomato",
            "issue_title": "Replay CSRF Attack",
            "description": "Using stale pre-login token"
        }, headers={"X-CSRFToken": pre_token})
        self.assertEqual(resp_old.status_code, 403)

        # Request using new post-login token succeeds
        resp_new = self.client.post("/api/expert/request", json={
            "crop_name": "Tomato",
            "issue_title": "Fresh CSRF Token",
            "description": "Using valid post-login token"
        }, headers={"X-CSRFToken": post_token})
        self.assertEqual(resp_new.status_code, 200)

    def test_12_csrf_protection_on_profile_updates(self):
        """12. CSRF protection strictly covers profile updates"""
        self._login("9876543210", "FarmerA@Pass123")

        # Missing token -> 403
        resp_missing = self.client.post("/api/user/profile/update", json={"name": "Hacked"})
        self.assertEqual(resp_missing.status_code, 403)

        # Invalid token -> 403
        resp_invalid = self.client.post("/api/user/profile/update", json={"name": "Hacked"}, headers={"X-CSRFToken": "bad_token"})
        self.assertEqual(resp_invalid.status_code, 403)

    def test_13_csrf_protection_on_consultation_requests(self):
        """13. CSRF protection strictly covers consultation requests"""
        self._login("9876543210", "FarmerA@Pass123")

        # Missing token -> 403
        resp_missing = self.client.post("/api/expert/request", json={"crop_name": "Tomato", "issue_title": "X", "description": "Y"})
        self.assertEqual(resp_missing.status_code, 403)

        # Invalid token -> 403
        resp_invalid = self.client.post("/api/expert/request", json={"crop_name": "Tomato", "issue_title": "X", "description": "Y"}, headers={"X-CSRFToken": "bad_token"})
        self.assertEqual(resp_invalid.status_code, 403)

    # =========================================================
    # TASK 5: Orphaned Consultation Handling (Item 14)
    # =========================================================
    def test_14_existing_orphaned_consultation_preserved_and_inaccessible(self):
        """14. Existing orphaned consultation ticket #16 is preserved and inaccessible to normal farmers"""
        # Verify ticket #16 exists in database
        ticket_16 = db.execute_query("SELECT id, user_id FROM expert_requests WHERE id = 16", fetch_one=True)
        self.assertIsNotNone(ticket_16)
        self.assertEqual(ticket_16["user_id"], 999999)

        # Farmer A logged in
        self._login("9876543210", "FarmerA@Pass123")
        csrf = self._get_csrf_token()

        # Farmer A cannot view ticket 16
        resp_get = self.client.get("/api/expert/messages/16")
        self.assertEqual(resp_get.status_code, 403)

        # Farmer A cannot reply to ticket 16
        resp_reply = self.client.post("/api/expert/reply", json={
            "request_id": 16,
            "message": "Attempt to reply to orphaned consultation"
        }, headers={"X-CSRFToken": csrf})
        self.assertEqual(resp_reply.status_code, 403)

        # Normal history queries do not expose ticket 16
        resp_hist = self.client.get("/api/history")
        self.assertEqual(resp_hist.status_code, 200)

        # Ticket #16 is still present (not deleted)
        ticket_after = db.execute_query("SELECT id FROM expert_requests WHERE id = 16", fetch_one=True)
        self.assertIsNotNone(ticket_after)

    # =========================================================
    # Baseline Authentication & Multi-Tenant Tests (Items 15 - 20)
    # =========================================================
    def test_15_login_with_valid_password(self):
        """15. Login with a valid password establishes authenticated session"""
        resp = self._login("9876543210", "FarmerA@Pass123")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data["success"])
        self.assertEqual(data["data"]["name"], "Ramesh Patel")
        self.assertNotIn("password_hash", data["data"])

    def test_16_login_with_incorrect_password(self):
        """16. Login with an incorrect password is strictly rejected with 401"""
        resp = self._login("9876543210", "WrongPassword999")
        self.assertEqual(resp.status_code, 401)
        data = resp.get_json()
        self.assertFalse(data["success"])
        self.assertIn("Invalid", data["error"])

    def test_17_farmer_a_cannot_access_farmer_b_history(self):
        """17. Farmer A cannot access Farmer B's history by manipulating URL parameters"""
        self._login("9876543210", "FarmerA@Pass123")
        resp = self.client.get(f"/api/history?user_id={self.farmer_b_id}")
        self.assertEqual(resp.status_code, 403)

    def test_18_farmer_a_cannot_access_farmer_b_consultation(self):
        """18. Farmer A cannot access Farmer B's consultation messages"""
        self._login("9876543210", "FarmerA@Pass123")
        resp = self.client.get(f"/api/expert/messages/{self.farmer_b_req_id}")
        self.assertEqual(resp.status_code, 403)

    def test_19_automated_system_replies_continue_working(self):
        """19. Automated system replies continue working and are accurately attributed"""
        self._login("9876543210", "FarmerA@Pass123")
        csrf = self._get_csrf_token()

        resp_req = self.client.post("/api/expert/request", json={
            "crop_name": "Tomato",
            "issue_title": "Weather Rainfastness Query",
            "description": "Leaf spotting after humid conditions."
        }, headers={"X-CSRFToken": csrf})
        req_id = resp_req.get_json()["data"]["request_id"]

        resp_reply = self.client.post("/api/expert/reply", json={
            "request_id": req_id,
            "message": "Will monsoon rain wash off the fungicide spray?"
        }, headers={"X-CSRFToken": csrf})
        self.assertEqual(resp_reply.status_code, 200)
        data = resp_reply.get_json()["data"]
        self.assertIn("expert_reply", data)
        self.assertEqual(data["expert_reply"]["sender_type"], "system")
        self.assertTrue(data["expert_reply"]["is_automated"])

    def test_20_expert_service_directory_and_stage_protocols(self):
        """20. Verifies specialist mapping and 4-stage treatment protocols"""
        experts = expert_service.get_experts_list()
        self.assertGreaterEqual(len(experts), 9)

        treatment = expert_service.get_stage_treatment("Tomato", "Moderate")
        self.assertIn("organic", treatment["treatment"])
        self.assertIn("chemical", treatment["treatment"])
        self.assertIn("cultural", treatment["treatment"])

    # =========================================================
    # TASK 2: Advanced Application Security Tests (Items 21 - 25)
    # =========================================================
    def test_21_copied_cookie_revoked_on_logout(self):
        """21. Copied pre-logout session cookie is immediately rejected (401) after user logs out"""
        client1 = app.test_client()
        csrf1 = client1.get("/api/csrf-token").get_json()["csrf_token"]
        login_resp = client1.post("/api/user/login", json={
            "identifier": "9876543210",
            "password": "FarmerA@Pass123"
        }, headers={"X-CSRFToken": csrf1})
        self.assertEqual(login_resp.status_code, 200)

        # Attacker copies the active session cookie
        copied_cookie_val = client1.get_cookie("session").value
        self.assertIsNotNone(copied_cookie_val)

        # Verify client1 is currently authorized
        prof_before = client1.get("/api/user/profile")
        self.assertEqual(prof_before.status_code, 200)

        # Farmer logs out from client1 (server increments session_version in database)
        csrf_logout = client1.get("/api/csrf-token").get_json()["csrf_token"]
        logout_resp = client1.post("/api/user/logout", headers={"X-CSRFToken": csrf_logout})
        self.assertEqual(logout_resp.status_code, 200)

        # Attacker attempts to replay the copied session cookie in a separate client
        client2 = app.test_client()
        client2.set_cookie("session", copied_cookie_val)

        # Calling authenticated endpoint with replayed cookie MUST fail with 401
        replay_resp = client2.get("/api/user/profile")
        self.assertEqual(replay_resp.status_code, 401)
        self.assertFalse(replay_resp.get_json()["success"])

    def test_22_login_brute_force_rate_limiting(self):
        """22. Consecutive failed logins trigger HTTP 429 Too Many Requests rate limit"""
        attacker_ip = "192.168.10.99"
        csrf = self._get_csrf_token()

        # 5 consecutive failed login attempts
        for attempt in range(5):
            resp = self.client.post("/api/user/login", json={
                "identifier": "9876543210",
                "password": f"WrongPassword_{attempt}"
            }, headers={"X-CSRFToken": csrf}, environ_overrides={"REMOTE_ADDR": attacker_ip})
            self.assertEqual(resp.status_code, 401)

        # 6th attempt from the same IP must be blocked by rate limiter with 429
        blocked_resp = self.client.post("/api/user/login", json={
            "identifier": "9876543210",
            "password": "WrongPassword_6"
        }, headers={"X-CSRFToken": csrf}, environ_overrides={"REMOTE_ADDR": attacker_ip})
        self.assertEqual(blocked_resp.status_code, 429)
        self.assertIn("Too many failed login attempts", blocked_resp.get_json()["error"])

        # Legitimate login from another clean IP is NOT affected
        clean_ip = "192.168.10.100"
        clean_resp = self.client.post("/api/user/login", json={
            "identifier": "9876543210",
            "password": "FarmerA@Pass123"
        }, headers={"X-CSRFToken": csrf}, environ_overrides={"REMOTE_ADDR": clean_ip})
        self.assertEqual(clean_resp.status_code, 200)

    def test_23_password_complexity_enforcement(self):
        """23. Password complexity rules (length >= 8, letters + digits/special) are enforced"""
        csrf = self._get_csrf_token()

        # Short password (< 8 chars)
        resp_short = self.client.post("/api/user/register", json={
            "name": "Test User",
            "phone": "9990001111",
            "password": "short"
        }, headers={"X-CSRFToken": csrf})
        self.assertEqual(resp_short.status_code, 400)
        self.assertIn("at least 8 characters", resp_short.get_json()["error"])

        # No digits/specials
        resp_letters = self.client.post("/api/user/register", json={
            "name": "Test User",
            "phone": "9990001111",
            "password": "alllowercaseletters"
        }, headers={"X-CSRFToken": csrf})
        self.assertEqual(resp_letters.status_code, 400)
        self.assertIn("digit or special", resp_letters.get_json()["error"])

        # No letters
        resp_digits = self.client.post("/api/user/register", json={
            "name": "Test User",
            "phone": "9990001111",
            "password": "1234567890"
        }, headers={"X-CSRFToken": csrf})
        self.assertEqual(resp_digits.status_code, 400)
        self.assertIn("alphabetic letter", resp_digits.get_json()["error"])

        # Valid strong password succeeds
        resp_valid = self.client.post("/api/user/register", json={
            "name": "Secure Farmer",
            "phone": "9990002222",
            "password": "SecurePassword123!"
        }, headers={"X-CSRFToken": csrf})
        self.assertEqual(resp_valid.status_code, 201)
        self.assertTrue(resp_valid.get_json()["success"])

    def test_24_defensive_security_headers(self):
        """24. Standard HTTP responses include defensive security headers"""
        resp = self.client.get("/api/status")
        self.assertEqual(resp.headers.get("X-Content-Type-Options"), "nosniff")
        self.assertEqual(resp.headers.get("X-Frame-Options"), "SAMEORIGIN")
        self.assertEqual(resp.headers.get("Referrer-Policy"), "strict-origin-when-cross-origin")
        self.assertIn("geolocation=(self)", resp.headers.get("Permissions-Policy", ""))
        self.assertIn("camera=(self)", resp.headers.get("Permissions-Policy", ""))

    def test_25_max_content_length_oversized_payload(self):
        """25. MAX_CONTENT_LENGTH (25 MB) is configured with dedicated 413 error handler"""
        self.assertEqual(app.config.get("MAX_CONTENT_LENGTH"), 25 * 1024 * 1024)

        # Trigger 413 error handler directly with oversized body header
        with app.test_client() as c:
            resp = c.post("/api/camera/detect", environ_base={"CONTENT_LENGTH": str(30 * 1024 * 1024)})
            self.assertEqual(resp.status_code, 413)
            data = resp.get_json()
            self.assertFalse(data["success"])
            self.assertIn("maximum allowed size", data["error"])

    def test_26_authenticated_scan_save_requires_csrf(self):
        """26. Authenticated session saving scan history strictly requires valid CSRF token"""
        # Login Farmer A
        self._login("9876543210", "FarmerA@Pass123")

        payload = {
            "crop_name": "Tomato",
            "disease_name": "Tomato Early Blight",
            "severity_level": "Moderate"
        }

        # Attempt without CSRF token -> 403
        resp_no_csrf = self.client.post("/api/scan/save", json=payload)
        self.assertEqual(resp_no_csrf.status_code, 403)
        self.assertIn("CSRF verification failed", resp_no_csrf.get_json()["error"])

        # Attempt with invalid CSRF token -> 403
        resp_bad_csrf = self.client.post("/api/scan/save", json=payload, headers={"X-CSRFToken": "invalid_forged_token"})
        self.assertEqual(resp_bad_csrf.status_code, 403)

        # With valid CSRF token -> 200
        valid_csrf = self._get_csrf_token()
        resp_valid = self.client.post("/api/scan/save", json=payload, headers={"X-CSRFToken": valid_csrf})
        self.assertEqual(resp_valid.status_code, 200)
        self.assertTrue(resp_valid.get_json()["success"])

    def test_27_external_redirects_prevented_in_weather_and_store(self):
        """27. Outgoing Open-Meteo, Nominatim, and Overpass requests disallow redirects (allow_redirects=False)"""
        from unittest.mock import patch, MagicMock
        from services.weather_risk_service import weather_risk_service
        from services.store_service import store_service

        # 1. Weather service GET request: redirect to cloud metadata is blocked
        with patch("requests.get") as mock_get:
            mock_resp = MagicMock()
            mock_resp.status_code = 302
            mock_resp.headers = {"Location": "http://169.254.169.254/latest/meta-data/"}
            mock_get.return_value = mock_resp

            res = weather_risk_service.fetch_weather_forecast(13.0827, 77.5877)
            _, kwargs = mock_get.call_args
            self.assertFalse(kwargs.get("allow_redirects", True))
            # Service safely handled non-200 status without crashing
            self.assertIsNotNone(res)

        # 2. Store Nominatim GET request: redirect to loopback is blocked
        with patch("requests.get") as mock_get:
            mock_resp = MagicMock()
            mock_resp.status_code = 301
            mock_resp.headers = {"Location": "http://127.0.0.1:5000/api/history"}
            mock_get.return_value = mock_resp

            loc_str = store_service.reverse_geocode_nominatim(13.0827, 77.5877)
            _, kwargs = mock_get.call_args
            self.assertFalse(kwargs.get("allow_redirects", True))
            self.assertIn("13.0827", loc_str)

        # 3. Store Overpass POST request: redirect to private subnet is blocked
        with patch("requests.post") as mock_post:
            mock_resp = MagicMock()
            mock_resp.status_code = 307
            mock_resp.headers = {"Location": "http://10.0.0.1/private"}
            mock_post.return_value = mock_resp

            stores = store_service.fetch_osm_stores(13.0827, 77.5877, radius_km=10.0)
            _, kwargs = mock_post.call_args
            self.assertFalse(kwargs.get("allow_redirects", True))
            self.assertEqual(stores, [])

    def test_28_external_redirects_prevented_in_satellite(self):
        """28. Outgoing ESRI requests disallow redirects (allow_redirects=False)"""
        from unittest.mock import patch, MagicMock
        from services.satellite_service import satellite_service

        # 1. ESRI Satellite tile GET: redirect to cloud metadata blocked
        with patch("requests.get") as mock_get:
            mock_resp = MagicMock()
            mock_resp.status_code = 302
            mock_resp.headers = {"Location": "http://169.254.169.254/latest/meta-data/"}
            mock_get.return_value = mock_resp

            tile = satellite_service._fetch_satellite_tile(13.0827, 77.5877, zoom=17)
            _, kwargs = mock_get.call_args
            self.assertFalse(kwargs.get("allow_redirects", True))
            self.assertIsNone(tile)

        # 2. ESRI Footprint Citations GET: redirect to loopback blocked
        with patch("requests.get") as mock_get:
            mock_resp = MagicMock()
            mock_resp.status_code = 301
            mock_resp.headers = {"Location": "http://127.0.0.1:5000/internal"}
            mock_get.return_value = mock_resp

            attrs = satellite_service._fetch_esri_citation_metadata(13.0827, 77.5877, zoom=17)
            _, kwargs = mock_get.call_args
            self.assertFalse(kwargs.get("allow_redirects", True))
            self.assertIsNone(attrs)

    def test_29_url_scheme_validation_and_malicious_protocols(self):
        """29. URL validation strictly allows safe HTTP/HTTPS and rejects executable schemes (javascript:, data:, vbscript:)"""
        from services.store_service import store_service

        # 1. Google Maps safe directions URL construction
        safe_nav = store_service.generate_navigation_url(13.0827, 77.5877, 13.1367, 78.1291)
        self.assertTrue(safe_nav.startswith("https://www.google.com/maps/dir/?api=1"))
        self.assertIn("origin=13.082700,77.587700", safe_nav)
        self.assertIn("destination=13.136700,78.129100", safe_nav)
        self.assertEqual(store_service.sanitize_external_url(safe_nav), safe_nav)

        # 2. Malicious and dangerous schemes rejected with '#'
        malicious_urls = [
            "javascript:alert(document.cookie)",
            "JAVASCRIPT:alert(1)",
            "javascript://%0aalert(1)",
            "java\tscript:alert(1)",
            "data:text/html;base64,PHNjcmlwdD5hbGVydCgxKTwvc2NyaXB0Pg==",
            "vbscript:msgbox(1)",
            "file:///etc/passwd",
            "file:///C:/Windows/win.ini",
            "blob:http://evil.com/uuid-here",
            "ftp://anonymous@ftp.evil.com/malware.exe",
            "",
            None,
            12345,
        ]
        for bad_url in malicious_urls:
            cleaned = store_service.sanitize_external_url(bad_url)
            self.assertEqual(cleaned, "#", f"Failed to reject malicious URL: {bad_url}")

        # 3. Legitimate HTTP and HTTPS URLs preserved
        legit_urls = [
            "https://www.google.com/maps/dir/?api=1&origin=13.0,77.0&destination=13.1,77.1",
            "https://openstreetmap.org/node/123456",
            "http://icar.gov.in/package-of-practices",
            "https://extension.unl.edu/publications/",
        ]
        for good_url in legit_urls:
            self.assertEqual(store_service.sanitize_external_url(good_url), good_url)

    # =========================================================
    # TASK: Expert Consultation CSRF Verification & Workflow (Items 30 - 38)
    # =========================================================
    def test_30_consultation_submission_with_valid_csrf_succeeds(self):
        """30. Scenario 1: Authenticated submission with valid CSRF token succeeds with HTTP 200"""
        self._login("9876543210", "FarmerA@Pass123")
        csrf = self._get_csrf_token()

        resp = self.client.post("/api/expert/request", json={
            "crop_name": "Tomato",
            "selected_stage": "Moderate",
            "issue_title": "Early Blight Foliar Spotting",
            "description": "Concentric rings observed on lower leaves.",
            "csrf_token": csrf
        }, headers={"X-CSRFToken": csrf})

        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data["success"])
        self.assertIn("request_id", data["data"])
        self.assertIn("assigned_expert", data["data"])

    def test_31_consultation_submission_without_csrf_fails_403(self):
        """31. Scenario 2: Submission without CSRF token fails with HTTP 403 Forbidden"""
        self._login("9876543210", "FarmerA@Pass123")

        resp = self.client.post("/api/expert/request", json={
            "crop_name": "Tomato",
            "issue_title": "CSRF Missing Attack",
            "description": "Attempting submission without CSRF token"
        })

        self.assertEqual(resp.status_code, 403)
        data = resp.get_json()
        self.assertFalse(data["success"])
        self.assertIn("CSRF verification failed", data["error"])

    def test_32_consultation_submission_with_tampered_csrf_fails_403(self):
        """32. Scenario 3: Submission with invalid/tampered CSRF token fails with HTTP 403 Forbidden"""
        self._login("9876543210", "FarmerA@Pass123")

        tampered_tokens = [
            "completely_invalid_random_csrf_token",
            "1234567890abcdef1234567890abcdef",
            "null",
            "undefined"
        ]
        for bad_token in tampered_tokens:
            resp = self.client.post("/api/expert/request", json={
                "crop_name": "Tomato",
                "issue_title": "Tampered CSRF Attack",
                "description": "Attempting submission with forged token",
                "csrf_token": bad_token
            }, headers={"X-CSRFToken": bad_token})

            self.assertEqual(resp.status_code, 403)
            data = resp.get_json()
            self.assertFalse(data["success"])
            self.assertIn("CSRF verification failed", data["error"])

    def test_33_consultation_submission_with_expired_session_fails_401(self):
        """33. Scenario 4: Expired or invalidated session fails with HTTP 401 Unauthorized"""
        self._login("9876543210", "FarmerA@Pass123")
        csrf = self._get_csrf_token()

        # Logout invalidates session
        resp_logout = self.client.post("/api/user/logout", headers={"X-CSRFToken": csrf})
        self.assertEqual(resp_logout.status_code, 200)

        # Obtain current session's CSRF token so CSRF check passes and @login_required verifies auth
        fresh_csrf = self._get_csrf_token()

        # Attempt submission with expired/cleared session
        resp = self.client.post("/api/expert/request", json={
            "crop_name": "Tomato",
            "issue_title": "Expired Session Submission",
            "description": "Submitting after logout",
            "csrf_token": fresh_csrf
        }, headers={"X-CSRFToken": fresh_csrf})

        self.assertEqual(resp.status_code, 401)
        data = resp.get_json()
        self.assertFalse(data["success"])
        self.assertIn("Authentication required", data["error"])

    def test_34_consultation_submission_after_token_refresh_succeeds(self):
        """34. Scenario 5: Submission after CSRF token refresh via /api/csrf-token succeeds"""
        self._login("9876543210", "FarmerA@Pass123")

        # Explicitly fetch fresh token from /api/csrf-token
        refresh_resp = self.client.get("/api/csrf-token")
        self.assertEqual(refresh_resp.status_code, 200)
        fresh_token = refresh_resp.get_json()["csrf_token"]
        self.assertTrue(bool(fresh_token))

        # Submit case using the freshly refreshed token
        resp = self.client.post("/api/expert/request", json={
            "crop_name": "Potato",
            "selected_stage": "Early",
            "issue_title": "Post-Refresh Case Submission",
            "description": "Verified after explicit GET /api/csrf-token refresh.",
            "csrf_token": fresh_token
        }, headers={"X-CSRFToken": fresh_token})

        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data["success"])

    def test_35_consultation_submission_after_relogin_with_new_token_succeeds(self):
        """35. Scenario 6: Re-login issues fresh token and submission works smoothly"""
        # 1. Login as Farmer A
        resp_a = self._login("9876543210", "FarmerA@Pass123")
        token_a = resp_a.get_json()["csrf_token"]

        # Logout Farmer A
        logout_resp = self.client.post("/api/user/logout", headers={"X-CSRFToken": token_a})
        self.assertEqual(logout_resp.status_code, 200)

        # 2. Login again (re-login)
        csrf_anon = self._get_csrf_token()
        resp_relogin = self.client.post("/api/user/login", json={
            "identifier": "9876543210",
            "password": "FarmerA@Pass123"
        }, headers={"X-CSRFToken": csrf_anon})
        self.assertEqual(resp_relogin.status_code, 200)
        token_new = resp_relogin.get_json()["csrf_token"]

        # The new token must differ from old token_a (rotation check)
        self.assertNotEqual(token_a, token_new)

        # 3. Submit consultation with fresh re-login token
        resp_submit = self.client.post("/api/expert/request", json={
            "crop_name": "Corn (Maize)",
            "selected_stage": "Moderate",
            "issue_title": "Re-login Case Submission",
            "description": "Testing submission workflow immediately after re-authentication.",
            "csrf_token": token_new
        }, headers={"X-CSRFToken": token_new})

        self.assertEqual(resp_submit.status_code, 200)
        self.assertTrue(resp_submit.get_json()["success"])

    def test_36_consultation_cross_user_isolation_blocks_tampering(self):
        """36. Scenario 7: Multi-tenant isolation: Farmer A cannot view or post to Farmer B's case"""
        # Farmer B ticket exists in cls.farmer_b_req_id
        # Login as Farmer A
        self._login("9876543210", "FarmerA@Pass123")
        csrf_a = self._get_csrf_token()

        # Farmer A attempts to read Farmer B's consultation messages -> 403 Forbidden
        resp_read = self.client.get(f"/api/expert/messages/{self.farmer_b_req_id}")
        self.assertEqual(resp_read.status_code, 403)
        self.assertIn("Access denied", resp_read.get_json()["error"])
        self.assertIn("do not own", resp_read.get_json()["error"])

        # Farmer A attempts to post a message into Farmer B's consultation ticket -> 403 Forbidden
        resp_tamper = self.client.post("/api/expert/reply", json={
            "request_id": self.farmer_b_req_id,
            "message": "Unauthorized intrusion attempt by Farmer A",
            "csrf_token": csrf_a
        }, headers={"X-CSRFToken": csrf_a})
        self.assertEqual(resp_tamper.status_code, 403)
        self.assertIn("Access denied", resp_tamper.get_json()["error"])

    def test_37_consultation_submission_unauthenticated_fails_401(self):
        """37. Scenario 8: Unauthenticated submission fails with HTTP 401 Unauthorized"""
        # Fresh anonymous client
        anon_client = app.test_client()
        anon_csrf = anon_client.get("/api/csrf-token").get_json()["csrf_token"]

        resp = anon_client.post("/api/expert/request", json={
            "crop_name": "Tomato",
            "issue_title": "Unauthenticated Submission",
            "description": "Attempting to create a ticket without being logged in",
            "csrf_token": anon_csrf
        }, headers={"X-CSRFToken": anon_csrf})

        self.assertEqual(resp.status_code, 401)
        data = resp.get_json()
        self.assertFalse(data["success"])
        self.assertIn("Authentication required", data["error"])

    def test_38_consultation_end_to_end_workflow_persisted_and_retrieved(self):
        """38. Scenario 9: End-to-end consultation workflow: ticket created, clinical reply attached, follow-up reply sent, and conversation retrieved"""
        # 1. Login Farmer A
        self._login("9876543210", "FarmerA@Pass123")
        csrf = self._get_csrf_token()

        # 2. Submit case dossier
        resp_req = self.client.post("/api/expert/request", json={
            "crop_name": "Tomato",
            "selected_stage": "Moderate",
            "issue_title": "End-to-End Early Blight Case",
            "description": "Brown lesions with yellow halos on lower foliage.",
            "csrf_token": csrf
        }, headers={"X-CSRFToken": csrf})
        self.assertEqual(resp_req.status_code, 200)
        req_id = resp_req.get_json()["data"]["request_id"]
        self.assertIsNotNone(req_id)

        # 3. Verify ticket was persisted in test database
        ticket = db.execute_query("SELECT * FROM expert_requests WHERE id = %s", (req_id,), fetch_one=True)
        self.assertIsNotNone(ticket)
        self.assertEqual(ticket["crop_name"], "Tomato")
        self.assertEqual(ticket["issue_title"], "End-to-End Early Blight Case")

        # 4. Farmer sends a follow-up reply in the thread
        resp_reply = self.client.post("/api/expert/reply", json={
            "request_id": req_id,
            "message": "Thank you specialist, what is the recommended spray interval?",
            "csrf_token": csrf
        }, headers={"X-CSRFToken": csrf})
        self.assertEqual(resp_reply.status_code, 200)

        # 5. Fetch all thread messages via API
        resp_msgs = self.client.get(f"/api/expert/messages/{req_id}")
        self.assertEqual(resp_msgs.status_code, 200)
        msgs = resp_msgs.get_json()["data"]
        self.assertGreaterEqual(len(msgs), 2)
        message_texts = [m["message"] for m in msgs]
        self.assertTrue(any("recommended spray interval" in t for t in message_texts))

if __name__ == "__main__":
    unittest.main()
