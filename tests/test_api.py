from io import BytesIO


def test_health(client):
    response = client.get('/health')
    assert response.status_code == 200
    assert response.json == {'status': 'ok'}


def test_upload_file(client):
    data = {'file': (BytesIO(b'line one\nline two\n'), 'test.txt')}
    response = client.post('/api/v1/upload', data=data, content_type='multipart/form-data')
    assert response.status_code == 201
    assert response.json['filename'] == 'test.txt'


def test_upload_no_file(client):
    response = client.post('/api/v1/upload', data={}, content_type='multipart/form-data')
    assert response.status_code == 400


def test_upload_invalid_extension(client):
    data = {'file': (BytesIO(b'content'), 'test.exe')}
    response = client.post('/api/v1/upload', data=data, content_type='multipart/form-data')
    assert response.status_code == 400


def test_random_line_no_files(client):
    response = client.get('/api/v1/random-line')
    assert response.status_code == 404


def test_random_line_json(client, sample_file):
    response = client.get('/api/v1/random-line', headers={'Accept': 'application/json'})
    assert response.status_code == 200
    assert response.content_type == 'application/json'
    data = response.json
    assert 'line' in data
    assert 'line_number' in data
    assert 'filename' in data
    assert 'most_frequent_letter' in data


def test_random_line_xml(client, sample_file):
    response = client.get('/api/v1/random-line', headers={'Accept': 'application/xml'})
    assert response.status_code == 200
    assert 'application/xml' in response.content_type
    assert b'<response>' in response.data


def test_random_line_plain(client, sample_file):
    response = client.get('/api/v1/random-line', headers={'Accept': 'text/plain'})
    assert response.status_code == 200
    assert response.content_type == 'text/plain; charset=utf-8'


def test_random_line_backwards(client, sample_file):
    response = client.get('/api/v1/random-line-backwards', headers={'Accept': 'application/json'})
    assert response.status_code == 200
    data = response.json
    assert 'line' in data


def test_longest_lines(client, sample_file):
    response = client.get('/api/v1/longest-lines')
    assert response.status_code == 200
    data = response.json
    assert 'lines' in data
    assert len(data['lines']) == 3
    assert data['lines'][0]['length'] >= data['lines'][1]['length']


def test_longest_lines_single(client, sample_file):
    response = client.get('/api/v1/longest-lines-single')
    assert response.status_code == 200
    data = response.json
    assert 'lines' in data
