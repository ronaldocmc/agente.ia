import unittest
from validar_coleta_v11 import validate
class Instrumentos(unittest.TestCase):
    def row(self):
        return dict(participante_id="P001",qp="QP2",tentativa_id="T1",escopo="documental",resultado="aprovado",commit="95c4f44",evidencia="fixture",acertos="2",acertos_possiveis="3")
    def test_vazio(self): self.assertEqual(validate([],[]),[])
    def test_valido(self): self.assertEqual(validate([self.row()],[]),[])
    def test_duplicado(self): self.assertTrue(validate([self.row(),self.row()],[]))
    def test_contagem(self):
        r=self.row();r["acertos"]="4";self.assertTrue(validate([r],[]))
    def test_ausencia(self):
        r=self.row();r["resultado"]="nao_executado";self.assertTrue(validate([r],[]))
    def test_rubrica(self):
        r=dict(tentativa_id="T1",avaliador_id="A01",adequacao="2",justificativa="1",implementacao="NA",seguranca="NA",transferencia="NA",falha_critica="NA")
        self.assertEqual(validate([self.row()],[r]),[])
        r["adequacao"]="3";self.assertTrue(validate([self.row()],[r]))
if __name__=="__main__": unittest.main()
