import unittest

from src.mac_cpu_snapshot import app_cpu_percent


class CpuSnapshotTests(unittest.TestCase):
    def test_sums_only_app_bundle_processes_and_normalizes(self):
        processes = (
            " 50.0 /Applications/Example App.app/Contents/MacOS/Example\n"
            " 10.0 /Applications/Example App.app/Contents/Frameworks/helper\n"
            " 80.0 /usr/bin/python3\n"
        )
        self.assertAlmostEqual(app_cpu_percent(processes, 4), 15.0)
        self.assertEqual(app_cpu_percent("", 4), 0.0)

    def test_rejects_invalid_cpu_count_and_malformed_output(self):
        with self.assertRaises(ValueError):
            app_cpu_percent("", 0)
        with self.assertRaises(ValueError):
            app_cpu_percent("not-a-process", 4)


if __name__ == "__main__":
    unittest.main()
