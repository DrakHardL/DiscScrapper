from mutagen.easyid3 import EasyID3 # Definition des tags audio
from moviepy import AudioFileClip   # Conversion du fichier AAC en MP3
from pytubefix import YouTube       # Téléchargement de la video youtube
from typing import Optional         # Typage statique pour les variables optionelles
from pathlib import Path            # Chemin du pc en local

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
    tracknumber: int
    album: Album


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


    def mp3_conversion(self) -> None:
        path = join(DOWNLOAD_PATH, self.infos.album.title, self.infos.title)

        if exists(f"{path}.mp3"):
            return

        file = AudioFileClip(path)
        file.write_audiofile(f"{path}.mp3")
        file.close()
        remove(path)


    def set_tags(self) -> None:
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
            self.mp3_conversion()
            self.set_tags()
        except Exception as err:
            print(err)
            return