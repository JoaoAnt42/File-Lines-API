from flask import request, g, Response
from app.api import api_bp
import json


def negotiate_response(data: dict, include_metadata: bool = False):
    accept = request.accept_mimetypes.best_match(
        ['text/plain', 'application/json', 'application/xml'],
        default='text/plain'
    )

    is_application_type = request.accept_mimetypes.best_match(['application/*']) is not None
    include_details = include_metadata or is_application_type

    if accept == 'application/json' or (is_application_type and accept != 'application/xml'):
        if include_details:
            response_data = {
                'line': data['line'],
                'line_number': data['line_number'],
                'filename': data['filename'],
                'most_frequent_letter': data.get('most_frequent_letter')
            }
        else:
            response_data = {'line': data['line']}
        return Response(
            json.dumps(response_data),
            mimetype='application/json'
        )

    if accept == 'application/xml':
        if include_details:
            xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<response>
    <line>{_escape_xml(data['line'])}</line>
    <lineNumber>{data['line_number']}</lineNumber>
    <filename>{_escape_xml(data['filename'])}</filename>
    <mostFrequentLetter>{data.get('most_frequent_letter') or ''}</mostFrequentLetter>
</response>'''
        else:
            xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<response>
    <line>{_escape_xml(data['line'])}</line>
</response>'''
        return Response(xml, mimetype='application/xml')

    return Response(data['line'], mimetype='text/plain')


def _escape_xml(text: str) -> str:
    return (text
            .replace('&', '&amp;')
            .replace('<', '&lt;')
            .replace('>', '&gt;')
            .replace('"', '&quot;')
            .replace("'", '&apos;'))


@api_bp.post('/upload')
def upload_file():
    if 'file' not in request.files:
        raise ValueError('No file provided')

    file = request.files['file']
    if file.filename == '':
        raise ValueError('No file selected')

    filename = g.file_service.save_file(file)
    return {'message': 'File uploaded successfully', 'filename': filename}, 201


@api_bp.get('/random-line')
def random_line():
    result = g.file_service.get_random_line()
    return negotiate_response(result)


@api_bp.get('/random-line-backwards')
def random_line_backwards():
    result = g.file_service.get_random_line_backwards()
    return negotiate_response(result)


@api_bp.get('/longest-lines')
def longest_lines():
    results = g.file_service.get_longest_lines_all_files(100)
    return {'lines': results}


@api_bp.get('/longest-lines-single')
def longest_lines_single():
    filename = request.args.get('filename')
    results = g.file_service.get_longest_lines_single_file(20, filename)
    return {'lines': results}
