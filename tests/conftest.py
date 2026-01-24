import pytest
import shutil
import os
from app import create_app


@pytest.fixture
def app():
    app = create_app('testing')
    yield app
    upload_folder = app.config['UPLOAD_FOLDER']
    if os.path.exists(upload_folder):
        shutil.rmtree(upload_folder)


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def sample_file(app):
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'test.txt')
    with open(filepath, 'w') as f:
        f.write("short\n")
        f.write("medium length line\n")
        f.write("this is a much longer line for testing\n")
    return 'test.txt'
