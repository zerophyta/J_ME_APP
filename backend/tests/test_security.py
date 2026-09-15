import io
import tempfile
import unittest
from pathlib import Path

from fastapi import UploadFile

from app.utils.file_upload import save_file
from app.utils.password_hash import hash_password, verify_password


class SecurityTests(unittest.TestCase):
    def test_password_hashing_is_secure(self):
        password = "StrongPass!123"
        hashed = hash_password(password)

        self.assertNotEqual(hashed, password)
        self.assertTrue(verify_password(password, hashed))
        self.assertFalse(verify_password("wrong-password", hashed))

    def test_save_file_rejects_path_traversal(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            upload = UploadFile(filename="../evil.txt", file=io.BytesIO(b"secret"))

            with self.assertRaises(ValueError):
                save_file(upload, temp_dir)


if __name__ == "__main__":
    unittest.main()
