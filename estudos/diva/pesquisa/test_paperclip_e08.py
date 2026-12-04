import importlib.util
import tempfile
import shutil
import unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("diva_e08_worker",HERE/"paperclip_worker.py")
worker=importlib.util.module_from_spec(spec)
spec.loader.exec_module(worker)

class E08Tests(unittest.TestCase):
    def test_equivalencia_e_revisao(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);shutil.copyfile(HERE/"PAPERCLIP_CENARIO_V1.json",p/"cenario.json")
            def call(role):
                return worker.work(role,p,{"agent":role,"run":"run-"+role,"company":"synthetic"})["resultado"]
            unico=call("unico")
            for r in worker.SPECIALISTS:call(r)
            equipe=call("revisor")
            self.assertEqual(unico,equipe)
            self.assertEqual(unico,{"agenda":["R01"],"tarefas":["R03"],"notas":["R04"],"despesas":["R05","R06"],"total_cents":28200,"decisao":"humana_pendente","enviado":False})
            a=worker.read(p/"agenda.json");a["resultado"]["agenda"]=["R02"];worker.save(p/"agenda.json",a)
            with self.assertRaises(ValueError):call("revisor")
    def test_sem_identidade(self):
        with self.assertRaises(ValueError):worker.work("unico",HERE,{})
