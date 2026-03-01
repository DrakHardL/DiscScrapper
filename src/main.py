from pytubefix import YouTube, Playlist
from models.video import Video, Titre, Album, DOWNLOAD_PATH
from typing import Iterable

import flet as ft
import re
import subprocess
import os
import threading


class App:
    def __init__(self, page: ft.Page) -> None:
        self.page = page
        self._global_page_parametres()
        self.url_page() # Launch the main view
        # self.informations_page("https://youtu.be/oPzKzSF-cWU?si=IybPF6VDc0M8tu2Z")

    def _global_page_parametres(self) -> None:
        ''' Configure the global window parametres '''
        self.page.title = "YouTube Downloader"
        self.page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
        self.page.vertical_alignment = ft.MainAxisAlignment.CENTER

    def _clean_page(self) -> None:
        ''' Delete all controls in the current window '''
        self.page.clean()
        self.page.floating_action_button = None

    def url_page(self) -> None:
        def on_url_input_change() -> None:
            def is_valide_url(url: str) -> bool:
                return re.match(r"https://(www|music)\.youtube\.com/(playlist|watch)", url.strip()) != None
            current_url = url_field.value

            if current_url == "":
                return
            next_button.disabled = not is_valide_url(current_url)

        def on_next_button_click() -> None:
            self.transition_page(url_field.value)
            #  self.informations_page(url_field.value)

        self._clean_page()

        next_button = ft.Button(
            content="Download",
            style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=10)),
            icon=ft.Icons.DOWNLOAD,
            disabled=True
        )

        url_field = ft.TextField(
            label="URL YouTube (vidéo ou playlist)",
            width=400,
            autofocus=True,
        )
        url_field.on_change=on_url_input_change
        next_button.on_click=on_next_button_click
        self.page.add(
            ft.Column(
                controls=[
                    ft.Text("YouTube Downloader", size=30, weight=ft.FontWeight.BOLD),
                    ft.Row(
                        [
                            url_field,
                            next_button
                        ],
                        alignment=ft.MainAxisAlignment.CENTER
                    ),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=20,
            )
        )

    def transition_page(self, url: str) -> None:
        ''' Show progress in fetch data '''
        self._clean_page()

        status_text: ft.Text = ft.Text()
        progress_bar: ft.ProgressBar = ft.ProgressBar(width=400, value=0)
        progress_text: ft.Text = ft.Text()

        def update_progress(current: int, total: int, status: str= "") -> None:
            status_text.value = status
            progress_bar.value = current / total
            progress_text.value = f"{current} / {total}"
            self.page.update()

        def load_url_data() -> None:
            album: Album = Album("", "", 0)
            youtube_elements: list[YouTube] = []
            if "playlist" in url:
                p = Playlist(url)
                youtube_elements: list[YouTube] = p.videos
                album = Album(p.title, "", 2025)
            else:
                youtube_elements = [YouTube(url)]
                album = Album(youtube_elements[0].title, youtube_elements[0].author, youtube_elements[0].publish_date.year) # type: ignore

            n = len(youtube_elements)
            videos: list[Video] = []
            for index, video in enumerate(youtube_elements, 0):
                print(">>> new piste loaded : ", video)
                videos.append(Video(video, Titre(video.title, index + 1, album)))
                update_progress(index, n)
            
            self.informations_page(videos)
        
        self.page.add(
            ft.Column([
                status_text,
                progress_text,
                progress_bar,
            ],
            spacing=10,
            alignment=ft.MainAxisAlignment.CENTER)
        )

        self.page.update()
        threading.Thread(target=load_url_data).start()
        # self.page.run_thread(load_url_data)

    def informations_page(self, videos: list[Video]) -> None:        
        ''' Show informations collector view '''
        self._clean_page()

        # UI elements
        ui_valide_button: ft.Button
        ui_pistes_name: ft.Column
        ui_field_author: ft.TextField
        ui_field_album: ft.TextField
        ui_field_date: ft.TextField

        def on_valide_click() -> None:
            _v = []
            al = Album(
                ui_field_album.value,
                ui_field_author.value,
                int(ui_field_date.value),
            )

            for text_field in ui_pistes_name.controls:
                video_data: Video = text_field.data
                _v.append(
                    Video(
                        video_data._elt,
                        Titre(
                            video_data.infos.title,
                            video_data.infos.tracknumber,
                            al
                        )
                    )
                )
            self.download_page(_v)

        def load_url_data() -> None:

            # Active les metadatas avec les bonnes valeurs
            ui_field_author.disabled = False
            ui_field_author.value = videos[0].infos.album.author

            ui_field_album.disabled = False
            ui_field_album.value = videos[0].infos.album.title

            ui_field_date.disabled = False
            ui_field_date.value = str(videos[0].infos.album.date)

            ui_valide_button.visible  = True

            for index, video in enumerate(videos, 0):
                print(">>> new piste loaded : ", video)
                ui_pistes_name.controls.append(ft.TextField(label=f"Piste n°{index}", width=300, value=video.infos.title, data=video))
            
            self.page.update()

        # Initialisation de la colonne des noms des pistes
        ui_pistes_name = ft.Column(
            spacing=10,
            scroll=ft.ScrollMode.AUTO,
            height=500
        )

        # Initialisation de l'input du nom de l'auteur
        ui_field_author = ft.TextField(
            label="Auteur",
            width=300,
            disabled=True
        )
        
        # Initialisation de l'input du nom de l'album
        ui_field_album = ft.TextField(
            label="Album",
            width=300,
            disabled=True
        )
        
        # Initialisation de l'input de la date de publication
        ui_field_date = ft.TextField(
            label="Date de publication",
            width=300,
            disabled=True
        )

        # Initialise le bouton de validation
        ui_valide_button = ft.Button(
            visible=False,
            content="Validé",
            style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=10)),
            icon=ft.Icons.CHECK,
            on_click=on_valide_click
        )

        self.page.add(
            ft.Column([
                ft.Row( # Header
                    [ft.Text("Informations Videos :", size= 24, weight=ft.FontWeight.BOLD), ui_valide_button],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN
                ),
                ft.Row(
                    controls=[
                        ft.Column(
                            controls=[
                                ft.Text("Métadonnées", size=20, weight=ft.FontWeight.BOLD),
                                ui_field_author,
                                ui_field_album,
                                ui_field_date,
                            ],
                            spacing=10,
                            alignment=ft.MainAxisAlignment.START
                        ),
                        ft.Column(
                            controls=[
                                ft.Text("Informations", size=20, weight=ft.FontWeight.BOLD),
                                ft.Column(
                                    controls=[
                                        ui_pistes_name,
                                    ],
                                    spacing=10,
                                )
                            ],
                            spacing=10,
                        )
                    ],
                    spacing=20,
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=20
            )
        )

        self.page.run_thread(load_url_data)

    def download_page(self, videos: Iterable[Video] = []) -> None:
        ''' Show the download view '''
        
        self._clean_page()

        status_text: ft.Text = ft.Text()
        progress_bar: ft.ProgressBar = ft.ProgressBar(width=400, value=0)
        progress_text: ft.Text = ft.Text()

        def download_pistes():
            total_videos = len(videos)
            update_progress(1, total_videos)
            for index, video in enumerate(videos, 1):
                try:
                    set_status(f"Téléchargement : {video.infos.title}")
                    video.download()

                    set_status(f"Conversion en mp3 : {video.infos.title}")
                    video.mp3_conversion()
                    
                    set_status(f"Création des tags : {video.infos.title}")
                    video.set_tags()
                    
                    update_progress(index, total_videos)
                except Exception as err:
                    print(err)
                    return
            self.download_complete_page()

        def set_status(text: str) -> None:
            status_text.value = text
            print(text)
            self.page.update()

        def update_progress(current: int, total: int) -> None:
            progress_bar.value = current / total
            progress_text.value = f"{current} / {total}"
            self.page.update()

        self.page.add(
            ft.Column([
                status_text,
                progress_text,
                progress_bar,
            ],
            spacing=10,
            alignment=ft.MainAxisAlignment.CENTER)
        )

        self.page.update()
        threading.Thread(target=download_pistes).start()
        # self.page.run_thread(download_pistes)

    def download_complete_page(self) -> None:
        self._clean_page()

        def on_open_folder_click() -> None:
            if os.path.exists(DOWNLOAD_PATH):
                if os.name == 'nt':  # Windows
                    subprocess.Popen(f'explorer {DOWNLOAD_PATH}')
                else:  # Linux/Mac
                    subprocess.Popen(['xdg-open', DOWNLOAD_PATH])

        self.page.add(
            ft.Column([
                ft.Text("Téléchargement terminé !", size=30, weight=ft.FontWeight.BOLD),
                ft.Button(
                    content="Ouvrir le dossier",
                    icon=ft.Icons.FOLDER_OPEN,
                    style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=10)),
                    on_click=lambda _: on_open_folder_click()
                ),
                ft.Button(
                    content="Retour",
                    icon=ft.Icons.HOME,
                    style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=10)),
                    on_click=lambda _: self.url_page()
                ),
            ],
            spacing=20,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            alignment=ft.MainAxisAlignment.CENTER)
        )


if __name__ == "__main__":
    ft.run(App)