import os
import random
from collections import Counter
from werkzeug.utils import secure_filename


class FileService:
    def __init__(self, upload_folder: str, allowed_extensions: set):
        self.upload_folder = upload_folder
        self.allowed_extensions = allowed_extensions

    def is_allowed_file(self, filename: str) -> bool:
        return '.' in filename and \
            filename.rsplit('.', 1)[1].lower() in self.allowed_extensions

    def save_file(self, file) -> str:
        filename = secure_filename(file.filename)
        if not filename:
            raise ValueError("Invalid filename")
        if not self.is_allowed_file(filename):
            raise ValueError("File type not allowed")

        filepath = os.path.join(self.upload_folder, filename)
        file.save(filepath)
        return filename

    def get_all_files(self) -> list[str]:
        if not os.path.exists(self.upload_folder):
            return []
        return [f for f in os.listdir(self.upload_folder)
                if os.path.isfile(os.path.join(self.upload_folder, f))
                and not f.startswith('.')]

    def get_file_lines(self, filename: str) -> list[str]:
        filepath = os.path.join(self.upload_folder, filename)
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"File '{filename}' not found")
        with open(filepath, 'r', encoding='utf-8') as f:
            return [line.rstrip('\n\r') for line in f.readlines()]

    def get_random_line(self, filename: str = None) -> dict:
        if filename:
            files = [filename]
        else:
            files = self.get_all_files()

        if not files:
            raise FileNotFoundError("No files uploaded")

        selected_file = random.choice(files)
        lines = self.get_file_lines(selected_file)

        if not lines:
            raise ValueError(f"File '{selected_file}' is empty")

        line_number = random.randint(0, len(lines) - 1)
        line_content = lines[line_number]

        return {
            'line': line_content,
            'line_number': line_number + 1,
            'filename': selected_file,
            'most_frequent_letter': self._get_most_frequent_letter(line_content)
        }

    def get_random_line_backwards(self) -> dict:
        result = self.get_random_line()
        result['line'] = result['line'][::-1]
        return result

    def get_longest_lines_all_files(self, count: int = 100) -> list[dict]:
        all_lines = []
        for filename in self.get_all_files():
            lines = self.get_file_lines(filename)
            for i, line in enumerate(lines):
                all_lines.append({
                    'line': line,
                    'line_number': i + 1,
                    'filename': filename,
                    'length': len(line)
                })

        all_lines.sort(key=lambda x: x['length'], reverse=True)
        return all_lines[:count]

    def get_longest_lines_single_file(self, count: int = 20, filename: str = None) -> list[dict]:
        if filename is None:
            files = self.get_all_files()
            if not files:
                raise FileNotFoundError("No files uploaded")
            files_with_mtime = [
                (f, os.path.getmtime(os.path.join(self.upload_folder, f)))
                for f in files
            ]
            filename = max(files_with_mtime, key=lambda x: x[1])[0]

        lines = self.get_file_lines(filename)
        indexed_lines = [
            {
                'line': line,
                'line_number': i + 1,
                'filename': filename,
                'length': len(line)
            }
            for i, line in enumerate(lines)
        ]

        indexed_lines.sort(key=lambda x: x['length'], reverse=True)
        return indexed_lines[:count]

    @staticmethod
    def _get_most_frequent_letter(text: str) -> str | None:
        letters = [c.lower() for c in text if c.isalpha()]
        if not letters:
            return None
        counter = Counter(letters)
        return counter.most_common(1)[0][0]
