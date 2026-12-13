from pathlib import Path
import re
import tomllib
import unittest

import yaml


ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / "docs/projeto-integrador"
LAB = ROOT / "laboratorios/plataforma-hospitalar"


class IntegrativeProjectTest(unittest.TestCase):
    def test_context_covers_actors_capabilities_and_architectural_constraints(self):
        text = (PROJECT / "contexto-comercio-eletronico.md").read_text(encoding="utf-8")
        required_terms = (
            "cliente",
            "marketplace",
            "provedor de pagamento",
            "transportadora",
            "nota fiscal",
            "catálogo",
            "carrinho",
            "pedidos",
            "pagamentos",
            "estoque",
            "entrega",
            "notificações",
            "disponibilidade",
            "consistência",
            "efeito único",
            "interoperabilidade",
            "privacidade",
            "rastreabilidade",
            "evolução",
        )
        for term in required_terms:
            self.assertIn(term.casefold(), text.casefold(), term)

    def test_hospital_case_moved_to_reference(self):
        text = (ROOT / "docs/referencia/caso-hospitalar.md").read_text(encoding="utf-8")
        for term in ("paciente", "operadora", "laboratório", "auditoria"):
            self.assertIn(term, text.casefold())
        self.assertFalse((PROJECT / "contexto-hospitalar.md").exists())

    def test_six_deliveries_are_structured_and_cumulative(self):
        text = (PROJECT / "incrementos.md").read_text(encoding="utf-8")
        headings = re.findall(r"(?m)^## Entrega (\d) · [^\n]*\{#entrega-(\d)\}$", text)
        deliveries = re.split(r"(?m)^## Entrega \d · [^\n]*$", text)[1:]

        self.assertEqual([(str(n), str(n)) for n in range(1, 7)], headings)
        self.assertEqual(6, len(deliveries))
        for number, delivery in enumerate(deliveries, start=1):
            for section in (
                "Pergunta da aula",
                "Artefatos",
                "Prova de conceito",
                "Conteúdo exercitado",
                "Commits e tag",
            ):
                self.assertIn(f"### {section}", delivery, f"entrega {number}")
            self.assertIn(f"`adr/ADR-00{number}-", delivery, f"entrega {number}")
            self.assertIn(f"entrega-{number}", delivery, f"entrega {number}")
            self.assertIn("casos-reais.md", delivery, f"entrega {number}")
            if number > 1:
                self.assertIn(
                    f"entrega {number - 1}",
                    delivery.casefold(),
                    f"entrega {number} não parte da anterior",
                )

    def test_coverage_map_links_every_module(self):
        text = (PROJECT / "cobertura-da-disciplina.md").read_text(encoding="utf-8")
        for slug in (
            "modulo-1-visao-geral",
            "modulo-2-apis",
            "modulo-3-servicos",
            "modulo-4-governanca",
            "modulo-5-eventos",
            "modulo-6-nuvem",
        ):
            self.assertIn(f"../{slug}/conceitos.md", text, slug)
            self.assertIn(f"../{slug}/padroes-e-decisoes.md", text, slug)
            self.assertIn(f"../{slug}/casos-reais.md", text, slug)
        for number in range(1, 14):
            self.assertRegex(text, rf"ODAs?[^|]*\b{number:02d}\b", f"ODA {number:02d}")

    def test_github_guide_covers_repository_from_scratch(self):
        text = (PROJECT / "repositorio-github.md").read_text(encoding="utf-8")
        for command in (
            "git config --global user.name",
            "gh auth login",
            "gh repo create",
            "git clone",
            "git commit -m",
            "git push -u origin main",
            "git tag -a entrega-1",
            "git push origin entrega-final",
        ):
            self.assertIn(command, text, command)

    def test_delivery_models_link_shared_architecture_references(self):
        text = (PROJECT / "modelos-de-entrega.md").read_text(encoding="utf-8")
        for label in (
            "Registro de decisão",
            "Cenário de atributo de qualidade",
            "Contrato de integração",
            "Evidência reproduzível",
        ):
            self.assertIn(label, text)
        for link in (
            "../referencia/template-adr.md",
            "../referencia/atributos-de-qualidade.md",
            "../referencia/catalogo-de-padroes.md",
            "../referencia/guia-de-ferramentas.md",
        ):
            self.assertIn(link, text)

    def test_assessment_weights_deliveries_and_history_summing_to_100(self):
        text = (PROJECT / "criterios-de-avaliacao.md").read_text(encoding="utf-8")
        rows = re.findall(r"(?m)^\|\s*([^|]+?)\s*\|\s*(\d+)%\s*\|", text)
        expected = {
            "Entrega 1 · Estilos arquiteturais": 15,
            "Entrega 2 · APIs": 15,
            "Entrega 3 · Serviços": 15,
            "Entrega 4 · Governança": 15,
            "Entrega 5 · Eventos": 15,
            "Entrega 6 · Nuvem": 15,
            "Repositório e histórico de commits": 10,
        }

        self.assertEqual(expected, dict((label.strip(), int(value)) for label, value in rows))
        self.assertEqual(100, sum(int(value) for _, value in rows))

    def test_project_pages_are_in_navigation(self):
        config = yaml.safe_load((ROOT / "mkdocs.yml").read_text(encoding="utf-8"))
        navigation = str(config["nav"])
        for page in (
            "projeto-integrador/index.md",
            "projeto-integrador/contexto-comercio-eletronico.md",
            "projeto-integrador/incrementos.md",
            "projeto-integrador/repositorio-github.md",
            "projeto-integrador/cobertura-da-disciplina.md",
            "referencia/caso-hospitalar.md",
            "projeto-integrador/modelos-de-entrega.md",
            "projeto-integrador/criterios-de-avaliacao.md",
        ):
            self.assertIn(page, navigation)

    def test_base_workspace_declares_runtime_and_development_dependencies(self):
        config = tomllib.loads((LAB / "pyproject.toml").read_text(encoding="utf-8"))
        project = config["project"]
        self.assertEqual(">=3.11", project["requires-python"])
        self.assertEqual(
            {
                "fastapi",
                "uvicorn",
                "pydantic",
                "httpx",
                "psycopg[binary]",
                "aio-pika",
                "opentelemetry-sdk",
                "opentelemetry-exporter-otlp-proto-http",
            },
            set(project["dependencies"]),
        )
        # pyyaml sustenta os testes de contrato do módulo 2, que leem o
        # openapi.yaml publicado para compará-lo ao contrato gerado pela
        # aplicação. Sem ele, `pip install -e ".[dev]"` deixa a oficina
        # quebrada com ModuleNotFoundError.
        self.assertEqual(
            {"pytest", "pytest-asyncio", "pyyaml"},
            set(project["optional-dependencies"]["dev"]),
        )
        self.assertTrue((LAB / "src/hospital/__init__.py").is_file())
        self.assertTrue((LAB / "tests/test_package.py").is_file())

    def test_workspace_readme_has_equivalent_posix_and_powershell_preparation(self):
        text = (LAB / "README.md").read_text(encoding="utf-8")
        for heading in ("### PowerShell", "### Shells POSIX"):
            self.assertIn(heading, text)
        self.assertEqual(2, text.count('pip install -e ".[dev]"'))
        self.assertEqual(2, text.count("python -m pytest tests"))


if __name__ == "__main__":
    unittest.main()
