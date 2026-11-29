import unittest
from simular import wer,rms,tool,run
class TestVoice(unittest.TestCase):
    def test_wer(self):
        self.assertEqual(wer("a b","a b"),0)
        self.assertEqual(wer("a b","a c"),.5)
        self.assertEqual(wer("a","a b c"),2)
        with self.assertRaises(ValueError): wer("","a")
    def test_signal(self):
        self.assertEqual(rms([]),0)
        self.assertEqual(rms([3,-3]),3)
    def test_policy(self):
        self.assertEqual(tool("alterar_agenda")["status"],"confirmation_required")
        self.assertEqual(tool("executar_codigo",True)["status"],"denied")
        self.assertEqual(tool("alterar_agenda",True)["status"],"confirmed")
    def test_labs(self):
        for n in range(1,13):
            with self.subTest(n=n): self.assertIsInstance(run(n),dict)
        self.assertEqual(run(6)["unique_events"],["A","B"])
        self.assertEqual(run(4)["total_ms"],sum(run(4)[x] for x in ("stt_ms","agent_ms","tts_ms","network_ms")))
        self.assertFalse(run(7)["silence"])
        self.assertFalse(run(9)["external_action_reversed"])
        self.assertFalse(run(11)["measured"])
if __name__=="__main__": unittest.main()
