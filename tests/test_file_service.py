import pytest
import os
import tempfile
from app.services import FileService


@pytest.fixture
def service():
    with tempfile.TemporaryDirectory() as tmpdir:
        yield FileService(tmpdir, {'txt'})


@pytest.fixture
def service_with_file(service):
    filepath = os.path.join(service.upload_folder, 'test.txt')
    with open(filepath, 'w') as f:
        f.write("hello world\n")
        f.write("foo bar baz\n")
        f.write("a\n")
    return service


def test_is_allowed_file(service):
    assert service.is_allowed_file('test.txt') is True
    assert service.is_allowed_file('test.exe') is False
    assert service.is_allowed_file('noextension') is False


def test_get_all_files_empty(service):
    assert service.get_all_files() == []


def test_get_file_lines(service_with_file):
    lines = service_with_file.get_file_lines('test.txt')
    assert len(lines) == 3
    assert lines[0] == 'hello world'


def test_get_file_lines_not_found(service):
    with pytest.raises(FileNotFoundError):
        service.get_file_lines('nonexistent.txt')


def test_get_random_line(service_with_file):
    result = service_with_file.get_random_line()
    assert 'line' in result
    assert 'line_number' in result
    assert result['filename'] == 'test.txt'


def test_get_random_line_no_files(service):
    with pytest.raises(FileNotFoundError):
        service.get_random_line()


def test_get_random_line_backwards(service_with_file):
    result = service_with_file.get_random_line_backwards()
    original = service_with_file.get_file_lines('test.txt')
    assert result['line'] in [line[::-1] for line in original]


def test_most_frequent_letter(service):
    assert service._get_most_frequent_letter('aabbc') == 'a'
    assert service._get_most_frequent_letter('HELLO') == 'l'
    assert service._get_most_frequent_letter('123') is None


def test_get_longest_lines_all_files(service_with_file):
    lines = service_with_file.get_longest_lines_all_files(2)
    assert len(lines) == 2
    assert lines[0]['length'] >= lines[1]['length']


def test_get_longest_lines_single_file(service_with_file):
    lines = service_with_file.get_longest_lines_single_file(2, 'test.txt')
    assert len(lines) == 2
    assert lines[0]['length'] >= lines[1]['length']
