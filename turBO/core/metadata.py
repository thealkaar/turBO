import os
import requests
from pathlib import Path
from typing import Optional, List, Dict, Any
from PIL import Image
import io


class TMDBClient:
    BASE_URL = "https://api.themoviedb.org/3"
    IMAGE_BASE = "https://image.tmdb.org/t/p/w500"

    def __init__(self, api_key: str = "", cache_dir: str = ""):
        self.api_key = api_key
        self.cache_dir = Path(cache_dir) if cache_dir else Path(__file__).parent.parent / "data" / "media_cache"
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def set_api_key(self, key: str):
        self.api_key = key

    def search(self, query: str) -> List[Dict[str, Any]]:
        if not self.api_key:
            return []
        try:
            resp = requests.get(
                f"{self.BASE_URL}/search/movie",
                params={"api_key": self.api_key, "query": query, "language": "en-US"},
                timeout=10
            )
            resp.raise_for_status()
            return resp.json().get('results', [])
        except Exception:
            return []

    def get_details(self, movie_id: int) -> Optional[Dict[str, Any]]:
        if not self.api_key:
            return None
        try:
            resp = requests.get(
                f"{self.BASE_URL}/movie/{movie_id}",
                params={"api_key": self.api_key, "language": "en-US", "append_to_response": "credits,videos"},
                timeout=10
            )
            resp.raise_for_status()
            return resp.json()
        except Exception:
            return None

    def download_poster(self, poster_path: str, movie_id: str) -> Optional[str]:
        if not poster_path:
            return None
        url = f"{self.IMAGE_BASE}{poster_path}"
        try:
            resp = requests.get(url, timeout=15)
            resp.raise_for_status()
            img = Image.open(io.BytesIO(resp.content))
            img.thumbnail((300, 450), Image.Resampling.LANCZOS)
            cache_path = self.cache_dir / f"movie_{movie_id}.jpg"
            img.save(cache_path, "JPEG", quality=85)
            return str(cache_path)
        except Exception:
            return None


class LastFMClient:
    BASE_URL = "https://ws.audioscrobbler.com/2.0/"

    def __init__(self, api_key: str = "", cache_dir: str = ""):
        self.api_key = api_key
        self.cache_dir = Path(cache_dir) if cache_dir else Path(__file__).parent.parent / "data" / "media_cache"
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def set_api_key(self, key: str):
        self.api_key = key

    def search_track(self, track: str, artist: str = "") -> List[Dict[str, Any]]:
        if not self.api_key:
            return []
        try:
            params = {
                "method": "track.search",
                "track": track,
                "api_key": self.api_key,
                "format": "json",
                "limit": 10
            }
            if artist:
                params["artist"] = artist
            resp = requests.get(self.BASE_URL, params=params, timeout=10)
            resp.raise_for_status()
            return resp.json().get('results', {}).get('trackmatches', {}).get('track', [])
        except Exception:
            return []

    def search_artist(self, artist: str) -> List[Dict[str, Any]]:
        if not self.api_key:
            return []
        try:
            resp = requests.get(self.BASE_URL, params={
                "method": "artist.search",
                "artist": artist,
                "api_key": self.api_key,
                "format": "json",
                "limit": 10
            }, timeout=10)
            resp.raise_for_status()
            return resp.json().get('results', {}).get('artistmatches', {}).get('artist', [])
        except Exception:
            return []

    def get_track_info(self, track: str, artist: str) -> Optional[Dict[str, Any]]:
        if not self.api_key:
            return None
        try:
            resp = requests.get(self.BASE_URL, params={
                "method": "track.getInfo",
                "track": track,
                "artist": artist,
                "api_key": self.api_key,
                "format": "json"
            }, timeout=10)
            resp.raise_for_status()
            return resp.json().get('track')
        except Exception:
            return None

    def get_album_info(self, artist: str, album: str) -> Optional[Dict[str, Any]]:
        if not self.api_key:
            return None
        try:
            resp = requests.get(self.BASE_URL, params={
                "method": "album.getInfo",
                "artist": artist,
                "album": album,
                "api_key": self.api_key,
                "format": "json"
            }, timeout=10)
            resp.raise_for_status()
            return resp.json().get('album')
        except Exception:
            return None

    def download_cover(self, image_url: str, identifier: str) -> Optional[str]:
        if not image_url:
            return None
        try:
            resp = requests.get(image_url, timeout=15)
            resp.raise_for_status()
            img = Image.open(io.BytesIO(resp.content))
            img.thumbnail((300, 300), Image.Resampling.LANCZOS)
            cache_path = self.cache_dir / f"song_{identifier}.jpg"
            img.save(cache_path, "JPEG", quality=85)
            return str(cache_path)
        except Exception:
            return None


class MusicBrainzClient:
    BASE_URL = "https://musicbrainz.org/ws/2/"

    def search_recording(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        try:
            resp = requests.get(
                f"{self.BASE_URL}recording",
                params={"query": query, "fmt": "json", "limit": limit},
                headers={"User-Agent": "turBO/1.0 (personal use)"},
                timeout=10
            )
            resp.raise_for_status()
            return resp.json().get('recordings', [])
        except Exception:
            return []

    def get_recording(self, mbid: str) -> Optional[Dict[str, Any]]:
        try:
            resp = requests.get(
                f"{self.BASE_URL}recording/{mbid}",
                params={"fmt": "json", "inc": "artists+releases+tags"},
                headers={"User-Agent": "turBO/1.0 (personal use)"},
                timeout=10
            )
            resp.raise_for_status()
            return resp.json()
        except Exception:
            return None


_tmdb_client: Optional[TMDBClient] = None
_lastfm_client: Optional[LastFMClient] = None
_musicbrainz_client: Optional[MusicBrainzClient] = None


def get_tmdb_client(api_key: str = "", cache_dir: str = "") -> TMDBClient:
    global _tmdb_client
    if _tmdb_client is None:
        _tmdb_client = TMDBClient(api_key, cache_dir)
    elif api_key:
        _tmdb_client.set_api_key(api_key)
    return _tmdb_client


def get_lastfm_client(api_key: str = "", cache_dir: str = "") -> LastFMClient:
    global _lastfm_client
    if _lastfm_client is None:
        _lastfm_client = LastFMClient(api_key, cache_dir)
    elif api_key:
        _lastfm_client.set_api_key(api_key)
    return _lastfm_client


def get_musicbrainz_client() -> MusicBrainzClient:
    global _musicbrainz_client
    if _musicbrainz_client is None:
        _musicbrainz_client = MusicBrainzClient()
    return _musicbrainz_client