"""Smoke tests locais com Chromium. Não executa LLM ou serviços externos."""
from pathlib import Path
import sys
import threading
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
PAGES = ["index.html", "orientador-aprendizagem.html", "comparar-tecnologias.html",
         "matriz.html", "grafo.html", "base-semantica.html", "interativo.html",
         "simuladores.html", *["simulador-s%02d.html" % i for i in range(1, 6)],
         *["formacao-individual-%02d.html" % i for i in (1,2,3,4,5,6,7,8,9,10)],
         "qualidade-laboratorios.html", "formacao-individual-11.html", *["laboratorios/agno-221/lab%02d/index.html" % i for i in range(1, 14)], "formacao-individual-12.html", "formacao-individual-13.html", "laboratorios/paperclip-13/index.html",
         *["laboratorios/paperclip-13/lab%02d/index.html" % i for i in range(1, 13)], "laboratorios/openbot-251/index.html", "gestao-segredos.html", "vault-interativo.html",
         "unesp-ia-vault.html", "laboratorios/vault/index.html",
         "laboratorios/vault/comparativo.html", "laboratorios/vault/implantacao-independente.html",
         *["laboratorios/vault/lab%02d.html" % i for i in range(1, 17)]]

def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(ROOT)))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_port}/"
    errors = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            for width in (1280, 390):
                page = browser.new_page(viewport={"width": width, "height": 900})
                # Impede chamadas externas; os testes são exclusivamente locais.
                page.route("**/*", lambda route: route.continue_() if route.request.url.startswith(base) else route.abort())
                failures = []
                page.on("pageerror", lambda error: failures.append(str(error)))
                for path in PAGES:
                    failures.clear()
                    try:
                        response = page.goto(base + path, wait_until="load", timeout=20000)
                        assert response and response.ok, "HTTP não OK"
                        assert page.locator("h1").first.is_visible(), "Título não visível"
                        if path in ("index.html", "grafo.html", "formacao-individual-13.html", "laboratorios/paperclip-13/lab01/index.html"):
                            nav = page.locator("aside.nav[data-nav='integrada']")
                            headings = nav.locator("h4").all_text_contents()
                            assert headings[:2] == ["INÍCIO E ORIENTAÇÃO", "BASE DE CONHECIMENTO"], headings
                            assert nav.locator("a[href$='/grafo.html']").count() == 1
                            assert nav.locator("a[href$='/orientador-aprendizagem.html']").count() == 1
                        if path.startswith("formacao-individual-"):
                            assert page.locator("#tutorial-guiado").count() == 1
                            assert page.locator("#enunciado-individual").count() == 1
                            assert page.locator(".tg-checklist").count() == 1
                            checklist = page.locator(".tg-checklist")
                            total = checklist.locator("input[type=checkbox]").count()
                            assert total >= 4, "Checklist incompleto"
                            checklist.locator("input[type=checkbox]").first.check()
                            assert f"1 de {total}" in checklist.locator(".tg-progress").inner_text()
                            checklist.locator("input[type=checkbox]").first.uncheck()
                            assert f"0 de {total}" in checklist.locator(".tg-progress").inner_text()
                        if path in tuple("formacao-individual-%02d.html" % i for i in (2,3,4,5,6,9,10)):
                            assert page.locator("#tg-02 .guide-figure svg").count() == 1
                            assert "Roteiro de evidências" in page.locator("#tg-06").inner_text()
                            assert page.locator(".tg-copy").count() > 0
                        if path in ("formacao-individual-11.html", "formacao-individual-12.html"):
                            expected = 15 if path.endswith("11.html") else 17
                            assert page.locator("#tutorial-guiado .tg-step").count() == expected
                            assert page.locator("#tutorial-guiado .guide-figure").count() >= 4
                            assert page.locator("#tutorial-guiado .tg-copy").count() > 0
                            assert page.locator("#enunciado-individual").count() == 1
                            page.locator(".tg-checklist input").first.check()
                            assert "1 de 6" in page.locator(".tg-progress").inner_text()
                        if path == "formacao-individual-13.html":
                            assert page.locator("#tutorial-guiado .tg-step").count() == 17
                            assert page.locator("#laboratorios a[href*='lab']").count() >= 12
                            assert page.locator(".tg-copy").count() > 0
                            page.locator(".tg-checklist input").first.check()
                            assert "1 de 6" in page.locator(".tg-progress").inner_text()
                        if path.startswith("laboratorios/agno-221/lab"):
                            assert page.locator(".tg-step").count() == 6
                            assert page.locator(".tg-copy").count() > 0
                            assert page.locator(".lab-nav").count() == 2
                        if path.startswith("laboratorios/paperclip-13/lab"):
                            assert page.locator(".tg-step").count() == 5
                            assert page.locator(".tg-copy").count() > 0
                        if path == "orientador-aprendizagem.html":
                            page.locator("#advGo").click()
                            assert page.locator("#advResult").text_content().strip(), "Sem resposta"
                            assert page.locator("#contractResult").inner_text().strip(), "Sem decisão"
                            page.locator("#advGoal").select_option("bots")
                            page.locator("#advOwn").check()
                            page.locator("#contractRun").click()
                            assert "Não atende aos requisitos" in page.locator("#contractResult").inner_text()
                            page.locator("#advOwn").uncheck()
                            page.locator("#advGoal").select_option("estado")
                            page.locator("#contractRun").click()
                            assert "LangGraph" in page.locator("#contractResult").inner_text()
                            assert page.locator("#contractChoice").count() == 1
                        if path == "laboratorios/vault/comparativo.html":
                            for tech in range(8):
                                page.locator("#tech").select_option(str(tech))
                                for case in range(12):
                                    page.locator("#case").select_option(str(case))
                                    assert "Não executado" in page.locator("#out").inner_text()
                            page.locator("#tech").select_option("1")
                            page.locator("#case").select_option("11")
                            assert "Erro do nó HTTP" in page.locator("#out").inner_text()
                            page.locator("#tech").select_option("0")
                            page.locator("#case").select_option("0")
                            assert "AUTHORIZED" in page.locator("#out").inner_text()
                        assert not failures, "; ".join(failures)
                        print("OK", width, path)
                    except Exception as exc:
                        errors.append(f"{width} {path}: {exc}")
                page.close()
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join()
    for error in errors:
        print(error, file=sys.stderr)
    return int(bool(errors))

if __name__ == "__main__":
    raise SystemExit(main())
