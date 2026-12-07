import random
from flask import Flask, render_template, redirect, url_for
from datetime import datetime
from urllib.parse import quote

import requests
from flask import Flask, render_template, redirect, url_for, request
from flask_bootstrap import Bootstrap5
from flask_wtf import FlaskForm
from wtforms import StringField
from wtforms.validators import DataRequired

app = Flask(__name__)

# For classroom demonstration only.
# In real applications, use a securely generated secret key
# and keep it out of source control.
app.config['SECRET_KEY'] = 'csumb-otter'

bootstrap = Bootstrap5(app)

class Playlist(FlaskForm):
    song_title = StringField(
        'Song Title', 
        validators=[DataRequired()]
    )

playlist = []
shuffle_mode = False

def store_song(my_song):
    playlist.append(dict(
        song = my_song,
        date = datetime.today()
    ))

def remove_song(my_song):
    if my_song in playlist:
        playlist.remove(my_song)
        
def search_itunes(term, limit):
    endpoint = "https://itunes.apple.com/search"
    payload = {
        "term": term,
        "media": "music",
        "entity": "song",
        "limit": limit,
        "country": "US"
    }
    response = requests.get(endpoint, params=payload, timeout=5)
    response.raise_for_status()
    data = response.json()
    return data.get("results", [])


@app.route("/lyrics")
def lyrics():
    artist = request.args.get("artist", "").strip()
    title = request.args.get("title", "").strip()
    lyrics_text = None
    error = None

    if artist and title:
        artist_path = quote(artist, safe="")
        title_path = quote(title, safe="")
        endpoint = f"https://api.lyrics.ovh/v1/{artist_path}/{title_path}"

        try:
            response = requests.get(endpoint, timeout=5)
            if response.status_code == 404:
                error = "Lyrics not found."
            else:
                response.raise_for_status()
                data = response.json()
                lyrics_text = data.get("lyrics")
                if not lyrics_text:
                    error = "Lyrics not found."
        except requests.RequestException:
            error = "Error fetching lyrics."
    return render_template("lyrics.html", artist=artist, title=title, lyrics=lyrics_text, error=error)

                
@app.route('/', methods=['GET', 'POST'])
def index():
    form = Playlist()
    if form.validate_on_submit():
        store_song(form.song_title.data)
        return redirect(url_for('vp'))
    return render_template('index.html', form=form)

@app.route('/view_playlist')
def vp():
    songs = list(playlist)
    if shuffle_mode:
        random.shuffle(songs)
    return render_template('vp.html', playlist=songs, shuffle_mode=shuffle_mode)

@app.route('/toggle_shuffle')
def toggle_shuffle():
    global shuffle_mode
    shuffle_mode = not shuffle_mode
    return redirect(url_for('vp'))