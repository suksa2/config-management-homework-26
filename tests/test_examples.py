"""Проверки трёх примеров конфигурации через stdin и stdout."""

import tomllib
import unittest

from test_cli import ROOT, translate

EXAMPLES = {
    "network": {
        "publicPort": 8080,
        "timeoutMs": 5000,
        "upstreamPorts": [8080, 8081, 8082],
        "portGroups": [[8080, 8081, 8082], [9090, 9091]],
    },
    "greenhouse": {
        "dayHours": [6, 12, 18],
        "watering": [[6, 12, 18], [8, 5, 10]],
        "targetHumidity": 65,
        "baselineHumidity": 65,
        "temperatureLimits": [[18, 24], [15, 20]],
    },
    "warehouse": {
        "palletCapacity": 24,
        "rackCapacity": [24, 24, 12],
        "zoneSlots": [[101, 102], [201, 202, 203], [301]],
        "closedSlots": [],
    },
}


class ExampleTest(unittest.TestCase):
    """Сравнить выходные TOML-документы с ожидаемыми значениями."""

    def test_examples(self):
        for name, expected in EXAMPLES.items():
            with self.subTest(example=name):
                path = ROOT / "examples" / f"{name}.cfg"
                result = translate(path.read_bytes())
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stderr, b"")
                document = tomllib.loads(result.stdout.decode("utf-8"))
                self.assertEqual(document, expected)
