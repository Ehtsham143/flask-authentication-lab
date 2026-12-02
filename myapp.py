from flask import Flask, jsonify

all_records = [
    {
        "name": "Radiohead",
        "albums": [
            {
                "title": "The King of Limbs",
                "description": "An experimental rock album."
            },
            {
                "title": "OK Computer",
                "description": "An alternative rock album."
            }
        ]
    },
    {
        "name": "Portishead",
        "albums": [
            {
                "title": "Dummy",
                "description": "A trip-hop album."
            },
            {
                "title": "Third",
                "description": "An experimental music album."
            }
        ]
    }
]

app = Flask(__name__)

# Hello World Route
@app.route('/')
def hello():
    return '<h1>Hello World!</h1>'

# Main Endpoints (Tasks 6 - 8)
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

# Exercise 1: Retrieve All Album Titles
@app.route('/records/all_albums/', methods=['GET'])
def get_all_albums():
    albums = []
    for item in all_records:
        for album in item['albums']:
            albums.append(album['title'])
    return jsonify(albums)

# Exercise 2: Retrieve a Specific Album Description
@app.route('/records/<bandname>/<albumname>/', methods=['GET'])
def get_album_description(bandname, albumname):
    for item in all_records:
        if item['name'].lower() == bandname.lower():
            for album in item['albums']:
                if album['title'].lower() == albumname.lower():
                    return jsonify({"description": album['description']})
            return jsonify({"message": "Album not found"})
    return jsonify({"message": "Band not found"})

# Exercise 3: Search Albums by Keyword
@app.route('/records/search/<keyword>/', methods=['GET'])
def search_albums(keyword):
    results = []
    for item in all_records:
        for album in item['albums']:
            if keyword.lower() in album['title'].lower():
                results.append({
                    "band": item['name'],
                    "album": album['title']
                })
    return jsonify(results)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
