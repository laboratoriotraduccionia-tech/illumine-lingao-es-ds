from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Iterable

CHAPTER_HEADING_RE = re.compile(
    r'^\s*#{1,6}\s*Cap[ií]tulo\s+(\d+)(?:\s*[:：.-]\s*|\s+)(.*?)\s*$',
    re.IGNORECASE
)

PLAIN_CHAPTER_RE = re.compile(
    r'^\s*Cap[ií]tulo\s+(\d+)(?:\s*[:：.-]\s*|\s+)(.*?)\s*$',
    re.IGNORECASE
)

BLOCK_MARKER_RE = re.compile(
    r'^\s*#{0,6}\s*(?:\*\*)?\s*Bloque\s+\d+\s+de\s+\d+\s*:?\s*(?:\*\*)?\s*$',
    re.IGNORECASE
)

HTML_CHAPTER_COMMENT_RE = re.compile(
    r'^\s*<!--\s*(?:INICIO|FIN)\s*:.*?-->\s*$',
    re.IGNORECASE
)

SEPARATOR_RE = re.compile(r'^\s*---\s*$')

CHINESE_NUM_MAP = {
    "（一）": "I",
    "（二）": "II",
    "（三）": "III",
    "（四）": "IV",
    "（五）": "V",
}


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write_text(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8")


def normalize_newlines(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n")


def clean_title_text(title: str) -> str:
    title = title.strip().strip(".:：-–— ")
    title = re.sub(r"\s+", " ", title)

    for zh, roman in CHINESE_NUM_MAP.items():
        title = title.replace(zh, roman)

    title = title.replace("Clark", "Kraak")

    return title


def renumber_chapter(num: int, offset: int = 4) -> int | None:
    new_num = num - offset
    return new_num if new_num > 0 else None

def is_block_marker(line: str) -> bool:
    return bool(BLOCK_MARKER_RE.match(line.strip()))


def is_html_chapter_comment(line: str) -> bool:
    return bool(HTML_CHAPTER_COMMENT_RE.match(line.strip()))


def is_separator(line: str) -> bool:
    return bool(SEPARATOR_RE.match(line.strip()))


def is_chapter_like_line(line: str) -> bool:
    stripped = line.strip()
    return bool(CHAPTER_HEADING_RE.match(stripped) or PLAIN_CHAPTER_RE.match(stripped))

def normalize_all_chapter_headings(text: str, offset: int = 4) -> str:
    text = normalize_newlines(text)
    lines = text.split("\n")

    out: list[str] = []
    last_chapter_title_normalized: str | None = None
    last_chapter_num: int | None = None
    pending_blank_after_heading = False

    for line in lines:
        stripped = line.strip()

        if is_block_marker(stripped):
            continue

        if is_html_chapter_comment(stripped):
            continue

        if is_separator(stripped):
            continue

        m = CHAPTER_HEADING_RE.match(stripped)
        if m:
            original_num = int(m.group(1))
            title = clean_title_text(m.group(2))
            new_num = renumber_chapter(original_num, offset=offset)
            effective_num = new_num if new_num is not None else original_num

            if title:
                new_heading = f"## Capítulo {effective_num}: {title}"
            else:
                new_heading = f"## Capítulo {effective_num}"

            new_norm = simplify_title(new_heading)

            if last_chapter_title_normalized == new_norm:
                continue

            # Caso: ya apareció "Capítulo 56: La ciudad de Lingao"
            # y luego aparece "# Capítulo 60" sin título.
            if last_chapter_num == effective_num and not title:
                continue

            while out and out[-1].strip() == "":
                out.pop()

            if out:
                out.append("")

            out.append(new_heading)
            out.append("")

            last_chapter_title_normalized = new_norm
            last_chapter_num = effective_num
            pending_blank_after_heading = True
            continue

        m_plain = PLAIN_CHAPTER_RE.match(stripped)
        if m_plain:
            original_num = int(m_plain.group(1))
            title = clean_title_text(m_plain.group(2))
            new_num = renumber_chapter(original_num, offset=offset)
            effective_num = new_num if new_num is not None else original_num

            if title:
                candidate = f"## Capítulo {effective_num}: {title}"
            else:
                candidate = f"## Capítulo {effective_num}"

            candidate_norm = simplify_title(candidate)

            if last_chapter_title_normalized == candidate_norm:
                continue

            if last_chapter_num == effective_num and not title:
                continue

            while out and out[-1].strip() == "":
                out.pop()

            if out:
                out.append("")

            out.append(candidate)
            out.append("")

            last_chapter_title_normalized = candidate_norm
            last_chapter_num = effective_num
            pending_blank_after_heading = True
            continue

        if stripped == "":
            if out and out[-1].strip() != "":
                out.append("")
            pending_blank_after_heading = False
            continue

        out.append(line)
        pending_blank_after_heading = False

    result = "\n".join(out)
    result = re.sub(r"\n{3,}", "\n\n", result)

    return result.strip() + "\n"

def simplify_title(line: str) -> str:
    line = line.strip()
    line = re.sub(r"^#+\s*", "", line)
    line = re.sub(r"\s+", " ", line)
    return line.lower().rstrip(".:： ")


def iter_md_files(path: Path) -> Iterable[Path]:
    if path.is_file() and path.suffix.lower() == ".md":
        yield path
        return

    if path.is_dir():
        for p in sorted(path.glob("*.md")):
            yield p


def output_path_for_file(p: Path, output_dir: Path | None) -> Path:
    if output_dir is None:
        return p.with_name(f"{p.stem}_renumerado{p.suffix}")

    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir / f"{p.stem}_renumerado{p.suffix}"


def process_file(path: Path, output_dir: Path | None, offset: int) -> Path:
    text = read_text(path)
    normalized = normalize_all_chapter_headings(text, offset=offset)

    out = output_path_for_file(path, output_dir)
    write_text(out, normalized)

    print(f"[OK] {path.name} -> {out}")
    return out


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Renumerar capítulos dentro de un Markdown único: # Capítulo 5 -> ## Capítulo 1."
    )
    parser.add_argument("path", help="Archivo .md o carpeta")
    parser.add_argument("--output-dir", default=None, help="Carpeta de salida")
    parser.add_argument("--offset", type=int, default=4, help="Número a restar. Por defecto: 4")
    args = parser.parse_args()

    target = Path(args.path)
    if not target.exists():
        raise FileNotFoundError(f"No existe la ruta: {target}")

    output_dir = Path(args.output_dir) if args.output_dir else None

    files = list(iter_md_files(target))
    if not files:
        raise FileNotFoundError("No se encontraron archivos .md")

    for f in files:
        process_file(f, output_dir, offset=args.offset)


if __name__ == "__main__":
    main()