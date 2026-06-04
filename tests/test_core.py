import tempfile
import unittest
from pathlib import Path

from merge_text.core import (
    add_text_files,
    build_merged_text,
    filter_text_files,
    is_text_file,
    read_text_file,
    remove_paths_at_indexes,
    write_merged_text,
)


class MergeTextCoreTests(unittest.TestCase):
    def test_builds_merged_text_in_selected_order_with_file_headers(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            first = root / "first.txt"
            second = root / "second.txt"
            first.write_text("alpha", encoding="utf-8")
            second.write_text("bravo\n", encoding="utf-8")

            merged = build_merged_text([first, second])

            self.assertEqual(
                merged,
                "===== first.txt =====\n"
                "alpha\n\n"
                "===== second.txt =====\n"
                "bravo\n",
            )

    def test_reads_cp949_text_when_utf8_fails(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "korean.txt"
            source.write_bytes("한글".encode("cp949"))

            self.assertEqual(read_text_file(source), "한글")

    def test_write_merged_text_creates_utf8_output(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "merged.txt"

            write_merged_text(output, "hello\n한글")

            self.assertEqual(output.read_text(encoding="utf-8"), "hello\n한글")

    def test_detects_text_and_binary_files(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            text_file = root / "source.txt"
            binary_file = root / "image.bin"
            text_file.write_text("line one\nline two", encoding="utf-8")
            binary_file.write_bytes(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR")

            self.assertTrue(is_text_file(text_file))
            self.assertFalse(is_text_file(binary_file))

    def test_filters_binary_files_from_selected_paths(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            first = root / "first.txt"
            binary = root / "data.bin"
            second = root / "second.csv"
            first.write_text("alpha", encoding="utf-8")
            binary.write_bytes(b"\x00\x01\x02\x03")
            second.write_text("bravo", encoding="utf-8")

            self.assertEqual(filter_text_files([first, binary, second]), [first, second])

    def test_add_text_files_appends_text_files_and_skips_duplicates_and_binary(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            first = root / "first.txt"
            second = root / "second.txt"
            binary = root / "data.bin"
            first.write_text("alpha", encoding="utf-8")
            second.write_text("bravo", encoding="utf-8")
            binary.write_bytes(b"\x00\x01\x02")

            files, skipped_binary, skipped_duplicate = add_text_files(
                [first],
                [first, binary, second],
            )

            self.assertEqual(files, [first, second])
            self.assertEqual(skipped_binary, 1)
            self.assertEqual(skipped_duplicate, 1)

    def test_remove_paths_at_indexes_removes_multiple_selected_items(self) -> None:
        paths = [Path("a.txt"), Path("b.txt"), Path("c.txt"), Path("d.txt")]

        self.assertEqual(remove_paths_at_indexes(paths, [1, 3]), [Path("a.txt"), Path("c.txt")])


if __name__ == "__main__":
    unittest.main()
