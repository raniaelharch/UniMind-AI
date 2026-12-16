
from pathlib import Path
import re
import unicodedata

import pymupdf
from docx import Document
from bs4 import BeautifulSoup


SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".html", ".htm", ".txt"}


class DocumentLoader:
    """Chargement et nettoyage des documents UniMind AI."""

    NAVIGATION_PATTERNS = [
        r"^nos formations$",
        r"^nos campus$",
        r"^nos chiffres cl[eé]s$",
        r"^recherche\s*&?\s*innovation$",
        r"^centre de carri[eè]res$",
        r"^plan de site$",
        r"^en savoir plus$",
        r"^je m'inscris$",
        r"^t[eé]l[eé]charger la brochure$",
        r"^accueil$",
        r"^menu$",
        r"^contact$",
        r"^mentions l[eé]gales$",
        r"^charte de protection des donn[eé]es.*$",
    ]

    COOKIE_PATTERNS = [
        r"nous utilisons.{0,30}cookies",
        r"en poursuivant.{0,40}navigation",
        r"acceptez l'utilisation des cookies",
        r"mesures d'audience",
        r"performance de ce site",
        r"contenus personnalis[eé]s",
        r"param[eè]tres des cookies",
        r"gestion des cookies",
    ]

    def load(self, file_path):
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"Document introuvable : {path}")

        extension = path.suffix.lower()

        if extension not in SUPPORTED_EXTENSIONS:
            raise ValueError(f"Format non supporté : {extension}")

        if extension == ".pdf":
            text = self._load_pdf(path)
        elif extension == ".docx":
            text = self._load_docx(path)
        elif extension in {".html", ".htm"}:
            text = self._load_html(path)
        else:
            text = path.read_text(
                encoding="utf-8",
                errors="replace"
            )

        text = self._clean_text(text)

        return {
            "text": text,
            "filename": path.name,
            "extension": extension,
            "characters": len(text),
        }

    @staticmethod
    def _load_pdf(path):
        pages = []

        with pymupdf.open(path) as pdf:
            for page_number, page in enumerate(pdf, start=1):

                # Extraction par blocs pour mieux respecter
                # la structure visuelle du document.
                blocks = page.get_text(
                    "blocks",
                    sort=True
                )

                page_blocks = []

                for block in blocks:
                    if len(block) < 5:
                        continue

                    block_type = block[6] if len(block) > 6 else 0

                    # Ignore les blocs qui ne sont pas du texte.
                    if block_type != 0:
                        continue

                    content = str(block[4]).strip()

                    if content:
                        page_blocks.append(content)

                page_text = "\n".join(page_blocks)

                if page_text.strip():
                    pages.append(
                        f"\n[Page {page_number}]\n{page_text}"
                    )

        return "\n".join(pages)

    @staticmethod
    def _load_docx(path):
        document = Document(path)

        paragraphs = [
            paragraph.text.strip()
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        ]

        # Extraction des tableaux.
        tables = []

        for table in document.tables:
            for row in table.rows:
                cells = [
                    cell.text.strip()
                    for cell in row.cells
                    if cell.text.strip()
                ]

                if cells:
                    tables.append(" | ".join(cells))

        return "\n".join(paragraphs + tables)

    @staticmethod
    def _load_html(path):
        html = path.read_text(
            encoding="utf-8",
            errors="replace"
        )

        soup = BeautifulSoup(html, "html.parser")

        for element in soup([
            "script",
            "style",
            "nav",
            "footer",
            "header",
            "noscript",
            "iframe",
            "form",
            "button",
        ]):
            element.decompose()

        # Supprime les éléments identifiés comme publicitaires
        # ou liés aux cookies.
        for element in soup.find_all(
            attrs={
                "class": re.compile(
                    r"cookie|navigation|navbar|footer|header|menu|popup|banner",
                    re.I
                )
            }
        ):
            element.decompose()

        return soup.get_text(separator="\n")

    @classmethod
    def _is_navigation_line(cls, line):
        normalized = line.lower().strip()

        if not normalized:
            return True

        for pattern in cls.NAVIGATION_PATTERNS:
            if re.fullmatch(pattern, normalized, re.I):
                return True

        return False

    @classmethod
    def _remove_cookie_content(cls, line):
        normalized = line.lower()

        positions = []

        for pattern in cls.COOKIE_PATTERNS:
            match = re.search(pattern, normalized, re.I)

            if match:
                positions.append(match.start())

        # Si une phrase de cookies commence au milieu d'une ligne,
        # conserve uniquement le texte qui la précède.
        if positions:
            line = line[:min(positions)]

        return line.strip()

    @staticmethod
    def _remove_urls(line):
        # Supprime les URL complètes.
        line = re.sub(
            r"https?://\S+|www\.\S+",
            " ",
            line,
            flags=re.I
        )

        # Supprime les chemins de navigation web.
        line = re.sub(
            r"\(/[a-zA-Z0-9_\-/#?=&.%]+\)",
            " ",
            line
        )

        return line

    @classmethod
    def _clean_text(cls, text):
        text = unicodedata.normalize("NFKC", str(text))

        text = text.replace("\x00", " ")
        text = text.replace("\ufeff", " ")
        text = text.replace("\u00a0", " ")

        cleaned_lines = []

        for original_line in text.splitlines():

            line = re.sub(
                r"[ \t]+",
                " ",
                original_line
            ).strip()

            if not line:
                continue

            # Ignore les marqueurs de page vides.
            if re.fullmatch(r"\[Page \d+\]", line, re.I):
                cleaned_lines.append(line)
                continue

            # Supprime les éléments de navigation.
            if cls._is_navigation_line(line):
                continue

            # Supprime les phrases liées aux cookies.
            line = cls._remove_cookie_content(line)

            if not line:
                continue

            # Nettoie les URL et chemins web.
            line = cls._remove_urls(line)

            # Supprime les caractères résiduels.
            line = re.sub(r"\s+", " ", line).strip()
            line = re.sub(r"^[|/\\\-:;,]+|[|/\\\-:;,]+$", "", line)

            if not line:
                continue

            # Ignore les lignes constituées uniquement de liens.
            if re.fullmatch(
                r"[\W_]+",
                line,
                flags=re.UNICODE
            ):
                continue

            # Élimine les lignes presque entièrement constituées
            # de caractères de navigation.
            if len(line) < 8 and not re.search(r"\w", line):
                continue

            cleaned_lines.append(line)

        # Regroupe les lignes sans créer de grands espaces.
        result = "\n".join(cleaned_lines)
        result = re.sub(r"\n{3,}", "\n\n", result)

        return result.strip()
