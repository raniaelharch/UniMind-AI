
import re


class TextSplitter:

    def __init__(self, chunk_size=1800, overlap=250):
        if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
            raise ValueError("Paramètres de découpage invalides.")

        self.chunk_size = chunk_size
        self.overlap = overlap

    def split(self, text):
        if not text or not text.strip():
            return []

        text = text.replace("\r\n", "\n").replace("\r", "\n")

        paragraphs = [
            p.strip()
            for p in re.split(r"\n\s*\n", text)
            if p.strip()
        ]

        chunks = []
        current = ""
        pending_heading = ""

        for paragraph in paragraphs:

            # Les marqueurs de page restent associés au contenu suivant.
            if re.fullmatch(r"\[Page\s+\d+\]", paragraph, re.IGNORECASE):
                if current:
                    current += "\n" + paragraph
                else:
                    pending_heading = (
                        pending_heading + "\n" + paragraph
                    ).strip()
                continue

            # Identifier les titres courts.
            is_heading = (
                len(paragraph) <= 100
                and (
                    paragraph.isupper()
                    or paragraph.endswith(":")
                )
            )

            if is_heading:
                if current:
                    candidate = current + "\n\n" + paragraph

                    if len(candidate) <= self.chunk_size:
                        current = candidate
                    else:
                        chunks.append(current.strip())
                        current = paragraph
                else:
                    current = (
                        pending_heading + "\n" + paragraph
                    ).strip()
                    pending_heading = ""

                continue

            paragraph = (
                pending_heading + "\n" + paragraph
            ).strip() if pending_heading else paragraph

            pending_heading = ""

            if len(paragraph) > self.chunk_size:
                if current:
                    chunks.append(current.strip())
                    current = ""

                pieces = self._split_long_text(paragraph)

                for piece in pieces:
                    if current and len(current) + len(piece) + 2 <= self.chunk_size:
                        current += "\n\n" + piece
                    else:
                        if current:
                            chunks.append(current.strip())
                        current = piece

                continue

            candidate = (
                current + "\n\n" + paragraph
                if current else paragraph
            )

            if len(candidate) <= self.chunk_size:
                current = candidate
            else:
                if current:
                    chunks.append(current.strip())

                tail = self._get_overlap(current, self.overlap)

                current = (
                    tail + "\n\n" + paragraph
                    if tail else paragraph
                )

        if current.strip():
            chunks.append(current.strip())

        if pending_heading.strip():
            chunks.append(pending_heading.strip())

        return chunks

    def _split_long_text(self, text):
        sentences = re.split(r"(?<=[.!?;:])\s+", text.strip())

        pieces = []
        current = ""

        for sentence in sentences:
            sentence = sentence.strip()

            if not sentence:
                continue

            if len(sentence) > self.chunk_size:
                if current:
                    pieces.append(current.strip())
                    current = ""

                words = sentence.split()
                word_chunk = ""

                for word in words:
                    candidate = (
                        word_chunk + " " + word
                        if word_chunk else word
                    )

                    if len(candidate) <= self.chunk_size:
                        word_chunk = candidate
                    else:
                        if word_chunk:
                            pieces.append(word_chunk.strip())
                        word_chunk = word

                if word_chunk:
                    pieces.append(word_chunk.strip())

                continue

            candidate = (
                current + " " + sentence
                if current else sentence
            )

            if len(candidate) <= self.chunk_size:
                current = candidate
            else:
                if current:
                    pieces.append(current.strip())
                current = sentence

        if current:
            pieces.append(current.strip())

        return pieces

    @staticmethod
    def _get_overlap(text, max_length):
        if not text or max_length <= 0:
            return ""

        tail = text[-max_length:]
        first_space = tail.find(" ")

        if first_space != -1:
            tail = tail[first_space + 1:]

        return tail.strip()
