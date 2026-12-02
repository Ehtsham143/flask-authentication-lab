from flask import Flask, jsonify, request

all_records = [
    {
        "name": "Radiohead",
        "albums": [
            {
                "title": "OK Computer",
                "songs": ["Airbag", "Paranoid Android", "Subterranean Homesick Alien"]
            },
            {
                "title": "The Bends",
                "songs": ["Planet Telex", "The Bends"]
            }
        ]
    },
    {
        "name": "Portishead",
        "albums": [
            {
                "title": "Dummy",
                "songs": ["Mysterons", "Sour Times"]
            }
        ]
    }
]

app = Flask(__name__)

@app.route('/records/', methods=['GET'])
def get_records():
    return jsonify(all_records)

@app.route('/records/all_bands/', methods=['GET'])
def get_bands():
    response = [item['name'] for item in all_records]
    return jsonify(response)

@app.route('/records/albums_by_band/<bandname>/', methods=['GET'])
def get_albums_by_band(bandname):
    response = {"message": "Band not found"}
    for item in all_records:
        if item["name"].lower() == bandname.lower():
            response = [album["title"] for album in item["albums"]]
            break
    return jsonify(response)

@app.route('/records/', methods=['POST'])
def create_a_record():
    if not request.is_json:
        return jsonify({'error': 'JSON data is required'}), 400
    data = request.get_json()
    if not data or not data.get('name'):
        return jsonify({'error': 'The new record needs a band name'}), 400
    new_record = {
        'name': data['name'],
        'albums': data.get('albums', [])
    }
    all_records.append(new_record)
    return jsonify({
        'message': 'Band created',
        'record': new_record,
        'url': '/records/{}'.format(new_record['name'])
    }), 201

@app.route('/records/<bandname>/albums/', methods=['POST'])
def add_album(bandname):
    if not request.is_json:
        return jsonify({'error': 'JSON data is required'}), 400
    data = request.get_json()
    if not data or not data.get('title'):
        return jsonify({'error': 'Album title is required'}), 400
    for band in all_records:
        if band['name'].lower() == bandname.lower():
            new_album = {
                'title': data['title'],
                'songs': data.get('songs', [])
            }
            band['albums'].append(new_album)
            return jsonify({
                'message': 'Album created',
                'album': new_album
            }), 201
    return jsonify({'error': 'Band name not found'}), 404

@app.route('/records/<bandname>/', methods=['PUT'])
def update_band(bandname):
    if not request.is_json:
        return jsonify({'error': 'JSON data is required'}), 400
    data = request.get_json()
    if not data or not data.get('name'):
        return jsonify({'error': 'A new band name is required'}), 400
    for band in all_records:
        if band['name'].lower() == bandname.lower():
            band['name'] = data['name']
            return jsonify({
                'message': 'Band updated',
                'record': band
            }), 200
    return jsonify({'error': 'Band name not found'}), 404

@app.route('/records/<bandname>/', methods=['DELETE'])
def delete_a_band(bandname):
    for band in all_records:
        if band['name'].lower() == bandname.lower():
            all_records.remove(band)
            return jsonify({
                'message': 'Band deleted successfully'
            }), 200
    return jsonify({'error': 'Band name not found'}), 404

@app.route('/records/<bandname>/<albumtitle>/<songtitle>/', methods=['DELETE'])
def delete_a_song(bandname, albumtitle, songtitle):
    for band in all_records:
        if band['name'].lower() == bandname.lower():
            for album in band['albums']:
                if album['title'].lower() == albumtitle.lower():
                    for song in list(album['songs']):
                        if song.lower() == songtitle.lower():
                            album['songs'].remove(song)
                            return jsonify({
                                'message': 'Song deleted successfully',
                                'album': album
                            }), 200
                    return jsonify({'error': 'Song not found'}), 404
            return jsonify({'error': 'Album not found'}), 404
    return jsonify({'error': 'Band name not found'}), 404

@app.route('/records/<bandname>/links/', methods=['GET'])
def get_band_links(bandname):
    for band in all_records:
        if band['name'].lower() == bandname.lower():
            return jsonify({
                'name': band['name'],
                'links': {
                    'self': '/records/{}/links/'.format(band['name']),
                    'albums': '/records/{}/albums/'.format(band['name']),
                    'delete': '/records/{}'.format(band['name'])
                }
            }), 200
    return jsonify({'error': 'Band name not found'}), 404

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
