from pathlib import Path

CATEGORY_MAP: dict[str, str] = {
    # Images
    "jpg": "Images", "jpeg": "Images", "png": "Images", "gif": "Images",
    "bmp": "Images", "tiff": "Images", "tif": "Images", "webp": "Images",
    "svg": "Images", "ico": "Images", "heic": "Images", "heif": "Images",
    "raw": "Images", "cr2": "Images", "nef": "Images", "arw": "Images",
    # Documents
    "pdf": "Documents", "doc": "Documents", "docx": "Documents",
    "xls": "Documents", "xlsx": "Documents", "ppt": "Documents",
    "pptx": "Documents", "txt": "Documents", "md": "Documents",
    "rtf": "Documents", "csv": "Documents", "odt": "Documents",
    "ods": "Documents", "odp": "Documents", "pages": "Documents",
    "numbers": "Documents", "key": "Documents",
    # Videos
    "mp4": "Videos", "mov": "Videos", "avi": "Videos", "mkv": "Videos",
    "wmv": "Videos", "flv": "Videos", "webm": "Videos", "m4v": "Videos",
    "mpg": "Videos", "mpeg": "Videos", "3gp": "Videos",
    # Audio
    "mp3": "Audio", "wav": "Audio", "flac": "Audio", "aac": "Audio",
    "ogg": "Audio", "m4a": "Audio", "wma": "Audio", "opus": "Audio",
    "aiff": "Audio", "aif": "Audio",
    # Archives
    "zip": "Archives", "tar": "Archives", "gz": "Archives", "bz2": "Archives",
    "xz": "Archives", "7z": "Archives", "rar": "Archives", "dmg": "Archives",
    "iso": "Archives", "tgz": "Archives", "tbz2": "Archives",
    # Code
    "py": "Code", "js": "Code", "ts": "Code", "java": "Code",
    "c": "Code", "cpp": "Code", "cc": "Code", "h": "Code", "hpp": "Code",
    "cs": "Code", "go": "Code", "rb": "Code", "rs": "Code",
    "sh": "Code", "bash": "Code", "zsh": "Code",
    "json": "Code", "yaml": "Code", "yml": "Code",
    "toml": "Code", "xml": "Code", "sql": "Code",
    "html": "Code", "htm": "Code", "css": "Code",
    "php": "Code", "swift": "Code", "kt": "Code", "dart": "Code",
    "lua": "Code", "r": "Code", "scala": "Code",
    "ex": "Code", "exs": "Code", "clj": "Code",
}


def categorize(file: Path) -> str:
    ext = file.suffix.lstrip(".").lower()
    return CATEGORY_MAP.get(ext, "Others")
