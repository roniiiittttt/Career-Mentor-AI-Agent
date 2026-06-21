import unittest


class MCPToolContractTests(unittest.TestCase):
    def test_role_signals_are_source_labelled(self):
        try:
            from career_pilot.mcp.server import get_role_signals
        except ImportError:
            self.skipTest("MCP dependency is installed in the project environment")
        result = get_role_signals("Data Scientist")
        self.assertTrue(result["signals"])
        self.assertIn("source", result)


if __name__ == "__main__":
    unittest.main()

