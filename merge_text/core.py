from __future__ import annotations

from pathlib import Path
from typing import Iterable


TEXT_ENCODINGS = ("utf-8", "utf-8-sig", "cp949")
TEXT_SAMPLE_SIZE = 8192
ALLOWED_CONTROL_BYTES = {9, 10, 12, 13}


def read_text_file(path: str | Path) -> str:
    source = Path(path)
    last_error: UnicodeDecodeError | None = None

    for encoding in TEXT_ENCODINGS:
        try:
            return source.read_text(encoding=encoding)
        except UnicodeDecodeError as exc:
            last_error = exc

    if last_error is not None:
        raise last_error
    return source.read_text()


def is_text_file(path: str | Path) -> bool:
    source = Path(path)
    sample = source.read_bytes()[:TEXT_SAMPLE_SIZE]
    if not sample:
        return True
    if _looks_binary(sample):
        return False

    for encoding in TEXT_ENCODINGS:
        try:
            sample.decode(encoding)
            return True
        except UnicodeDecodeError:
            continue
    return False


def filter_text_files(paths: Iterable[str | Path]) -> list[Path]:
    return [Path(path) for path in paths if is_text_file(path)]


def add_text_files(
    current_paths: Iterable[str | Path],
    new_paths: Iterable[str | Path],
) -> tuple[list[Path], int, int]:
    result = [Path(path) for path in current_paths]
    existing = {path.resolve() for path in result}
    skipped_binary = 0
    skipped_duplicate = 0

    for new_path in new_paths:
        path = Path(new_path)
        resolved = path.resolve()
        if resolved in existing:
            skipped_duplicate += 1
            continue
        if not is_text_file(path):
            skipped_binary += 1
            continue
        result.append(path)
        existing.add(resolved)

    return result, skipped_binary, skipped_duplicate


def remove_paths_at_indexes(
    paths: Iterable[str | Path],
    indexes: Iterable[int],
) -> list[Path]:
    indexes_to_remove = set(indexes)
    return [
        Path(path)
        for index, path in enumerate(paths)
        if index not in indexes_to_remove
    ]


def _looks_binary(sample: bytes) -> bool:
    if b"\x00" in sample:
        return True

    control_count = sum(
        1
        for byte in sample
        if byte < 32 and byte not in ALLOWED_CONTROL_BYTES
    )
    return control_count / len(sample) > 0.05


def build_merged_text(paths: Iterable[str | Path]) -> str:
    sections: list[str] = []

    for path in paths:
        source = Path(path)
        text = read_text_file(source)
        if not text.endswith("\n"):
            text += "\n"
        sections.append(f"===== {source.name} =====\n{text}")

    return "\n".join(sections)


def write_merged_text(path: str | Path, text: str) -> None:
    Path(path).write_text(text, encoding="utf-8")
