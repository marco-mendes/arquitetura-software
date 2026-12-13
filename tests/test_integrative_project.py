from pathlib import Path
import re
import tomllib
import unittest

import yaml


ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / "docs/projeto-integrador"
LAB = ROOT / "laboratorios/plataforma-hospitalar"


class IntegrativeProjectTest(unittest.TestCase):
    PAGE = PROJECT / "index.md"

    def test_project_is_a_single_page(self):
        pages = sorted(path.name for path in PROJECT.glob("*.md"))
        self.assertEqual(["index.md"], pages)
        self.assertTrue((PROJECT / "incrementos/index.html").is_file())

    def test_page_has_statement_context_and_sections(self):
        text = self.PAGE.read_text(encoding="utf-8")
        for heading in (
            "## Enunciado",
            "## Loja Aurora",
            "## Documento de arquitetura",
            "## Provas de conceito",
            "## Repositório no GitHub",
            "## Avaliação",
            "## Cobertura da disciplina",
            "## Envio",
        ):
            self.assertIn(heading, text)
        for term in (
            "marketplace",
            "provedor de pagamento",
            "transportadora",
            "nota fiscal",
            "estoque",
            "efeito único",
            "rastreabilidade",
            "evolução de contrato",
        ):
            self.assertIn(term, text.casefold(), term)

    def test_page_uses_four_svg_figures_with_textual_reading(self):
        text = self.PAGE.read_text(encoding="utf-8")
        figures = re.findall(r"!\[[^\]]+\]\(\.\./assets/images/(pi-[a-z-]+\.svg)\)", text)
        self.assertEqual(4, len(figures))
        for name in figures:
            self.assertTrue((ROOT / "docs/assets/images" / name).is_file(), name)
        self.assertEqual(4, text.count("**Leitura textual da figura:**"))

    def test_architecture_parts_adrs_and_pocs(self):
        text = self.PAGE.read_text(encoding="utf-8")
        for number in range(1, 8):
            self.assertRegex(text, rf"(?m)^\| {number} · ", f"parte {number}")
        for number in range(1, 7):
            self.assertIn(f"`ADR-00{number}`", text)
        for number in range(1, 4):
            self.assertRegex(text, rf"(?m)^\| {number} · [^|]+\|[^|]+\|", f"POC {number}")

    def test_coverage_links_every_module_and_real_case(self):
        text = self.PAGE.read_text(encoding="utf-8")
        for slug in (
            "modulo-1-visao-geral",
            "modulo-2-apis",
            "modulo-3-servicos",
            "modulo-4-governanca",
            "modulo-5-eventos",
            "modulo-6-nuvem",
        ):
            self.assertIn(f"../{slug}/index.md", text, slug)
            self.assertIn(f"../{slug}/casos-reais.md", text, slug)

    def test_github_steps_from_scratch(self):
        text = self.PAGE.read_text(encoding="utf-8")
        for command in (
            "git config --global user.name",
            "gh auth login",
            "gh repo create loja-aurora-arquitetura --public --clone",
            "git commit -m",
            "git push -u origin main",
            "git tag -a entrega-final",
            "git push origin entrega-final",
        ):
            self.assertIn(command, text, command)

    def test_assessment_percentages_sum_to_100(self):
        text = self.PAGE.read_text(encoding="utf-8")
        rows = re.findall(r"(?m)^\|\s*([^|]+?)\s*\|\s*(\d+)%\s*\|", text)
        self.assertEqual(8, len(rows))
        self.assertEqual(100, sum(int(value) for _, value in rows))

    def test_project_and_hospital_case_are_in_navigation(self):
        config = yaml.safe_load((ROOT / "mkdocs.yml").read_text(encoding="utf-8"))
        navigation = str(config["nav"])
        for page in (
            "projeto-integrador/index.md",
            "referencia/caso-hospitalar.md",
            "referencia/template-adr.md",
        ):
            self.assertIn(page, navigation)

    def test_figures_match_generator(self):
        import importlib.util

        spec = importlib.util.spec_from_file_location("figuras_projeto", ROOT / "scripts/figuras_projeto.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        for name, figure in module.FIGURAS.items():
            published = (ROOT / "docs/assets/images" / f"{name}.svg").read_text(encoding="utf-8")
            self.assertEqual(figure.svg(), published, name)

    def test_home_page_declares_the_graded_activity(self):
        import sys

        sys.path.insert(0, str(ROOT / "scripts"))
        import validate_content

        docs = ROOT / "docs"
        text = (docs / "index.md").read_text(encoding="utf-8")
        self.assertIn("## Atividade avaliativa", text)
        self.assertIn("(projeto-integrador/index.md)", text)
        self.assertIn("vale 40 pontos", text)
        self.assertEqual([], validate_content.validate_document(docs / "index.md", docs))
        self.assertTrue(validate_content._ASSESSMENT_VOCABULARY.search("vale 40 pontos"))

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
