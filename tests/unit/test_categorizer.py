from pathlib import Path
from folderizer.categorizer import categorize


def test_images():
    assert categorize(Path("photo.jpg")) == "Images"
    assert categorize(Path("photo.jpeg")) == "Images"
    assert categorize(Path("photo.png")) == "Images"
    assert categorize(Path("photo.gif")) == "Images"
    assert categorize(Path("icon.svg")) == "Images"
    assert categorize(Path("img.webp")) == "Images"


def test_documents():
    assert categorize(Path("report.pdf")) == "Documents"
    assert categorize(Path("doc.docx")) == "Documents"
    assert categorize(Path("sheet.xlsx")) == "Documents"
    assert categorize(Path("notes.txt")) == "Documents"
    assert categorize(Path("readme.md")) == "Documents"
    assert categorize(Path("data.csv")) == "Documents"


def test_videos():
    assert categorize(Path("movie.mp4")) == "Videos"
    assert categorize(Path("clip.mov")) == "Videos"
    assert categorize(Path("video.avi")) == "Videos"
    assert categorize(Path("film.mkv")) == "Videos"


def test_audio():
    assert categorize(Path("song.mp3")) == "Audio"
    assert categorize(Path("track.flac")) == "Audio"
    assert categorize(Path("sound.wav")) == "Audio"
    assert categorize(Path("music.aac")) == "Audio"


def test_archives():
    assert categorize(Path("files.zip")) == "Archives"
    assert categorize(Path("backup.tar")) == "Archives"
    assert categorize(Path("data.gz")) == "Archives"
    assert categorize(Path("archive.7z")) == "Archives"


def test_code():
    assert categorize(Path("script.py")) == "Code"
    assert categorize(Path("app.js")) == "Code"
    assert categorize(Path("main.java")) == "Code"
    assert categorize(Path("config.json")) == "Code"
    assert categorize(Path("styles.css")) == "Code"
    assert categorize(Path("page.html")) == "Code"


def test_unknown_extension_returns_others():
    assert categorize(Path("file.xyz")) == "Others"
    assert categorize(Path("mystery.abc")) == "Others"
    assert categorize(Path("data.foobar")) == "Others"


def test_no_extension_returns_others():
    assert categorize(Path("README")) == "Others"
    assert categorize(Path("Makefile")) == "Others"


def test_uppercase_extension_normalized():
    assert categorize(Path("PHOTO.JPG")) == "Images"
    assert categorize(Path("doc.PDF")) == "Documents"
    assert categorize(Path("SCRIPT.PY")) == "Code"
