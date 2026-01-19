from mutagen.easyid3 import EasyID3
from moviepy import AudioFileClip
from pytubefix import YouTube
from typing import Optional
from pathlib import Path

from dataclasses import dataclass
from os.path import exists, join
from os import remove


# Chemin de téléchargement des pistes audio
DOWNLOAD_PATH = join(Path.home(), "Downloads")


@dataclass
class Album:
    title: str
    author: str
    date: int

@dataclass
class Titre:
    title: str
    album: Album
    tracknumber: int


class Video:
    ''' Permet le téléchargement et la manipulation des paramétre de la vidéo '''
    def __init__(self, youtube: YouTube, titre: Titre) -> None:
        self._elt: YouTube = youtube
        self.infos: Titre = titre


    def download(self) -> Optional[str]:
        path = join(DOWNLOAD_PATH, self.infos.album.title)
        
        if not exists(join(path, self.infos.title)) \
        or (not exists(join(path, f"{self.infos.title}.mp3"))):
            stream = self._elt.streams.get_audio_only()
            if stream:
                return stream.download(path, self.infos.title)


    def mp3conversion(self) -> None:
        path = join(DOWNLOAD_PATH, self.infos.album.title, self.infos.title)

        if exists(f"{path}.mp3"):
            return

        file = AudioFileClip(path)
        file.write_audiofile(f"{path}.mp3")
        file.close()
        remove(path)


    def setTags(self) -> None:
        path = join(DOWNLOAD_PATH, self.infos.album.title, f"{self.infos.title}.mp3")
        audio = EasyID3(path)

        audio["artist"] = [self.infos.album.author]
        audio["albumartist"] = [self.infos.album.author]
        audio["album"] = [self.infos.album.title]
        audio["date"] = [str(self.infos.album.date)]
        audio["title"] = [self.infos.title]
        audio["tracknumber"] = [str(self.infos.tracknumber)]

        audio.save()


    def process(self) -> None:
        try:
            self.download()
            self.mp3conversion()
            self.setTags()
        except Exception:
            return


# Exemple d'utilisation de la classe Video
if __name__ == "__main__":
    video = Video(YouTube(
        "https://music.youtube.com/watch?v=3dm_5qWWDV8&si=YqVKLKdv9B3icvA2"
    ), Titre(
        "Hysteria",
        Album(
            "Absolution",
            "Muse",
            2023
        ),
        8
    )).process()