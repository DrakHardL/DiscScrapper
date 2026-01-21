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
        videos: Iterable[Video] = []

        def on_valide_click() -> None:
            _v: Iterable[Video] = []
            for text_field in name_fields_column.controls:
                _v.append(
                    Video(
                        text_field.data,
                        Titre(
                            text_field.value, # type: ignore
                            len(_v),
                            Album( 
                                album_field.value,
                                author_field.value,
                                int(date_field.value),
                            )
                        )
                    )
                )
            self.download_page(_v)

        def load_url_data() -> None:
            def add_name_field() -> None:
                name_fields_column.controls.append(
                    ft.Row(
                        controls=[ft.TextField(label="Nom", width=250)],
                        spacing=10,
                    )
                )
                self.page.update()
            
            if "playlist" in url:
                p = Playlist(url)
                videos = p.videos
                album = Album(p.title, "", 2025)
            else:
                videos = [YouTube(url)]
                album = Album(videos[0].title, videos[0].author, videos[0].publish_date.year) # type: ignore

            for video in videos:
                print(video)
                name_fields_column.controls.append(ft.TextField(label="Nom", width=300, value=video.title, data=video))

        name_fields_column = ft.Column(spacing=10, scroll=ft.ScrollMode.AUTO, height=500)
        author_field = ft.TextField(label=f"Auteur", width=300, value=album.author)
        album_field = ft.TextField(label="Album", width=300, value=album.title)
        date_field = ft.TextField(label=f"Date de publication", width=300, value=f"{album.date}")

        name_section = ft.Column(
            controls=[
                name_fields_column,
            ],
            spacing=10,
        )

        left_panel = ft.Column(
            controls=[
                ft.Text("Métadonnées", size=20, weight=ft.FontWeight.BOLD),
                author_field,
                album_field,
                date_field,
            ],
            spacing=10,
        )

        right_panel = ft.Column(
            controls=[
                ft.Text("Informations", size=20, weight=ft.FontWeight.BOLD),
                name_section
            ],
            spacing=10,
        )

        panels_row = ft.Row(
            controls=[left_panel, right_panel],
            spacing=20,
            alignment=ft.MainAxisAlignment.CENTER,
        )
        self.page.floating_action_button = download_btn = ft.FloatingActionButton(
            icon=ft.Icons.CHECK,
            on_click=on_valide_click
        )

        main_column = ft.Column(
            controls=[
                ft.Text("Informations vidéo", size=24, weight=ft.FontWeight.BOLD),
                panels_row,
            ],
            spacing=20,
        )

        self.page.add(main_column)

        load_url_data()

    def download_page(self, videos: Iterable[Video] = []) -> None:
        ''' Show the download view '''
        self._clean_page()

        status_text: ft.Text = ft.Text()

        def set_status(text: str) -> None:
            status_text.value = text
            print(text)
            self.page.update()

        self.page.add(status_text)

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


if __name__ == "__main__":
    ft.run(App)