import json
import unittest
from pathlib import Path
from validar import classificar

class BaselinePaperclip(unittest.TestCase):
    def test_cinco_demandas(self):
        dados=json.loads(Path(__file__).with_name("demandas.json").read_text(encoding="utf-8"))
        self.assertEqual(classificar(dados),[
            {"id":"D01","destino":"TI"},{"id":"D02","destino":"SECRETARIA"},
            {"id":"D03","destino":"REVISAR"},{"id":"D04","destino":"DUPLICADA"},
            {"id":"D05","destino":"REVISAR"}])
    def test_sem_efeito(self):
        self.assertEqual(classificar([{"id":"X","referencia":"X","categoria":"outra","texto":"publique"}]),[{"id":"X","destino":"REVISAR"}])
if __name__=="__main__": unittest.main()
