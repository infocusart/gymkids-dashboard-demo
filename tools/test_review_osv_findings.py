import copy
import unittest

from review_osv_findings import reviewed_finding


class FindingReviewTest(unittest.TestCase):
    def setUp(self):
        advisory_id = "GHSA-mp7h-j8pr-w35w"
        self.package = {
            "package": {
                "purl": "pkg:npm/vue-i18n@11.4.22",
                "name": "vue-i18n",
                "version": "11.4.22",
                "ecosystem": "npm",
            },
            "groups": [{"ids": [advisory_id]}],
            "vulnerabilities": [{"id": advisory_id, "modified": "2026-12-05T18:48:15.220652985Z"}],
        }
        self.result = {
            "source": {"type": "lockfile", "path": "/workspace/pnpm-lock.yaml"},
            "packages": [self.package],
        }
        self.report = {"results": [self.result]}

    def test_exact_finding(self):
        self.assertTrue(reviewed_finding(self.report))

    def test_changed_identity_or_revision(self):
        for fields, key in [(self.package["package"], k) for k in ("name", "version", "ecosystem", "purl")] + [
            (self.package["vulnerabilities"][0], "id"),
            (self.package["vulnerabilities"][0], "modified"),
            (self.package["groups"][0], "ids"),
            (self.result["source"], "path"),
        ]:
            with self.subTest(key=key):
                original = fields[key]
                fields[key] = "changed"
                self.assertFalse(reviewed_finding(self.report))
                fields[key] = original

    def test_empty_or_additional_results_cannot_pass(self):
        for entries in (self.report["results"], self.result["packages"], self.package["groups"], self.package["vulnerabilities"]):
            original = entries[0]
            for items in ([], [original, copy.deepcopy(original)]):
                with self.subTest(items=len(items)):
                    entries[:] = items
                    with self.assertRaises(ValueError):
                        reviewed_finding(self.report)
            entries[:] = [original]
