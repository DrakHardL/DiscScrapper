from pytubefix import YouTube, Playlist
from video import Video, Titre, Album
from typing import Iterable

import flet as ft
import re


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
            self.informations_page(url_field.value)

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

    def informations_page(self, url: str) -> None:        
        ''' Show informations collector view '''
        self._clean_page()

        album: Album = Album("", "", 0)

        # UI elements
        ui_valide_button: ft.Button
        ui_pistes_name: ft.Column
        ui_field_author: ft.TextField
        ui_field_album: ft.TextField
        ui_field_date: ft.TextField

        ui_loading_spiner: ft.ProgressRing

        def on_valide_click() -> None:
            _v = []
            for text_field in ui_pistes_name.controls:
                _v.append(
                    Video(
                        text_field.data,
                        Titre(
                            text_field.value, # type: ignore
                            len(_v),
                            Album( 
                                ui_field_album.value,
                                ui_field_author.value,
                                int(ui_field_date.value),
                            )
                        )
                    )
                )
            self.download_page(_v)

        def load_url_data() -> None:
            videos = []
            album: Album
            if "playlist" in url:
                p = Playlist(url)
                videos = p.videos
                album = Album(p.title, "", 2025)
            else:
                videos = [YouTube(url)]
                album = Album(videos[0].title, videos[0].author, videos[0].publish_date.year) # type: ignore
            
            # Active les metadatas avec les bonnes valeurs
            ui_field_author.disabled = False
            ui_field_author.value = album.author

            ui_field_album.disabled = False
            ui_field_album.value = album.title

            ui_field_date.disabled = False
            ui_field_date.value = str(album.date)

            ui_loading_spiner.visible = False
            ui_valide_button.visible  = True

            for index, video in enumerate(videos, 0):
                print(">>> new piste loaded : ", video)
                ui_pistes_name.controls.append(ft.TextField(label=f"Piste n°{index}", width=300, value=video.title, data=video))
            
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

        # Initialisation du spiner de chargement
        ui_loading_spiner = ft.ProgressRing(
            visible=True
        )

        self.page.add(
            ft.Column([
                ft.Row( # Header
                    [ft.Text("Informations Videos :", size= 24, weight=ft.FontWeight.BOLD), ui_loading_spiner, ui_valide_button],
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

        # load_url_data()

    def download_page(self, videos: Iterable[Video] = []) -> None:
        ''' Show the download view '''

        self._clean_page()

        status_text: ft.Text = ft.Text()

        def download_pistes():
            for video in videos:
                try:
                    set_status(f"Téléchargement : {video.infos.title}")
                    video.download()

                    set_status(f"Conversion en mp3 : {video.infos.title}")
                    video.mp3conversion()
                    
                    set_status(f"Création des tags : {video.infos.title}")
                    video.setTags()
                except Exception as err:
                    print(err)
                    return

        def set_status(text: str) -> None:
            status_text.value = text
            print(text)
            self.page.update()

        self.page.add(status_text)

        self.page.run_thread(download_pistes)


if __name__ == "__main__":
    ft.run(App)