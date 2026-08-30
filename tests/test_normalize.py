import unittest

from linkcensus.model import normalize_url


class NormalizeUrlTests(unittest.TestCase):
    def test_removes_known_tracking_parameters_but_preserves_real_query(self) -> None:
        result = normalize_url(
            "HTTPS://Example.COM:443/article?utm_source=news&id=42&fbclid=abc#comments"
        )

        self.assertEqual(result.value, "https://example.com/article?id=42")
        self.assertEqual(result.removed_parameters, ("fbclid", "utm_source"))

    def test_normalizes_empty_path_and_default_http_port(self) -> None:
        result = normalize_url("http://Example.com:80")

        self.assertEqual(result.value, "http://example.com/")

    def test_rejects_non_http_scheme(self) -> None:
        result = normalize_url("file:///secret.txt")

        self.assertIsNone(result.value)
        self.assertEqual(result.error, "unsupported scheme")

    def test_rejects_missing_hostname(self) -> None:
        result = normalize_url("https:///missing-host")

        self.assertIsNone(result.value)
        self.assertEqual(result.error, "missing hostname")
