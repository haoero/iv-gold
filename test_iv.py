import unittest
from iv_core import calculate_expected_move, generate_iron_condor_setups

class TestIVCore(unittest.TestCase):
    def test_expected_move(self):
        em_abs, em_pct = calculate_expected_move(10.5, 150.0)
        self.assertEqual(em_abs, 10.5)
        self.assertAlmostEqual(em_pct, 0.07, places=3)
        
    def test_iron_condor_setups(self):
        setups = generate_iron_condor_setups(150.0, 10.0)
        # 铁壁阵 (1.6x) -> 16 offset -> sell_put 134, sell_call 166
        a = setups['铁壁阵 (A)']
        self.assertEqual(a['sell_put'], 134.0)
        self.assertEqual(a['buy_put'], 129.0)
        self.assertEqual(a['sell_call'], 166.0)
        self.assertEqual(a['buy_call'], 171.0)
        
        # 搏杀阵 (1.0x) -> 10 offset -> sell_put 140, sell_call 160
        c = setups['搏杀阵 (C)']
        self.assertEqual(c['sell_put'], 140.0)
        self.assertEqual(c['sell_call'], 160.0)

if __name__ == '__main__':
    unittest.main()
