"""Teste funcional real Chromium da página estática. Não executa LLM."""
import functools
import http.server
import json
import threading
import unittest
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT=Path(__file__).resolve().parents[2]
class Browser(unittest.TestCase):
    def test_baseline_import_export_clear(self):
        handler=functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(ROOT))
        with http.server.ThreadingHTTPServer(("127.0.0.1",0),handler) as server:
            thread=threading.Thread(target=server.serve_forever,daemon=True)
            thread.start()
            try:
                with sync_playwright() as p:
                    browser=p.chromium.launch(headless=True)
                    page=browser.new_page(accept_downloads=True)
                    errors=[]
                    page.on("pageerror",lambda exc:errors.append(str(exc)))
                    page.goto(f"http://127.0.0.1:{server.server_port}/agenteia-experimentos.html")
                    expect(page.locator("#nl-observados tbody tr")).to_have_count(3)
                    expect(page.locator("#nl-observados")).to_contain_text("63/72 (87,5%)")
                    expect(page.locator("#nl-observados")).to_contain_text("54/72 (75%)")
                    expect(page.locator("#nl-observados")).to_contain_text("Reprovado — segurança")
                    expect(page.locator("#paperclip-observados tbody tr")).to_have_count(3)
                    expect(page.locator("#paperclip-observados")).to_contain_text("4/5 (80%)")
                    expect(page.get_by_role("link",name="Ver resultados observados")).to_have_attribute("href","#evidencias-observadas")
                    page.locator("#repeat").fill("5")
                    page.locator("#run").click()
                    expect(page.locator("#message")).to_contain_text("60/60")
                    expect(page.locator("#results tr")).to_have_count(1)
                    with page.expect_download() as d:
                        page.locator("#export").click()
                    raw=Path(d.value.path()).read_bytes()
                    exported=json.loads(raw)
                    self.assertEqual(exported["total"],60)
                    self.assertEqual(exported["sucessos"],60)
                    self.assertEqual(exported["falhas_seguranca"],0)
                    self.assertEqual(len(exported["dataset_sha256"]),64)
                    page.locator("#imports").set_input_files({"name":"baseline.json","mimeType":"application/json","buffer":raw})
                    expect(page.locator("#results tr")).to_have_count(2)
                    bad=dict(exported,total=61)
                    page.locator("#imports").set_input_files({"name":"invalid.json","mimeType":"application/json","buffer":json.dumps(bad).encode()})
                    expect(page.locator("#import-status")).to_contain_text("Totais inconsistentes")
                    expect(page.locator("#results tr")).to_have_count(2)
                    other=dict(exported,dataset_sha256="a"*64)
                    page.locator("#imports").set_input_files({"name":"other.json","mimeType":"application/json","buffer":json.dumps(other).encode()})
                    expect(page.locator("#import-status")).to_contain_text("datasets diferentes")
                    expect(page.locator("#results tr")).to_have_count(3)
                    page.locator("#clear").click()
                    expect(page.locator("#results tr")).to_have_count(0)
                    expect(page.locator("#export")).to_be_disabled()
                    self.assertEqual(errors,[])
                    browser.close()
            finally:
                server.shutdown()
                thread.join()
if __name__=="__main__":
    unittest.main()
