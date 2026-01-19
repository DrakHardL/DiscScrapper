from video import Video, Titre, Album, DOWNLOAD_PATH
from pytubefix import YouTube, Playlist
import flet as ft
import asyncio
import os
import re

class App:
    def __init__(self, page: ft.Page) -> None:
        self.page = page
        self.page.title = "YouTube Downloader"
        self.page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
        self.page.vertical_alignment = ft.MainAxisAlignment.CENTER

        # self.accueil_page()
        self.infos_page("https://youtu.be/Y4R6k8_iIkE?si=TZAp0vEgvtBgY6rL")
    
    def infos_page(self, url: str) -> None:
        self.page.clean()

        author_field = ft.TextField(label="Auteur", width=300)
        album_field = ft.TextField(label="Album", width=300)
        date_field = ft.TextField(label="Date", width=300)
        genre_field = ft.TextField(label="Genre", width=300)

        # TODO Generate by Youtube(url)
        name_field = ft.TextField(label="Nom", width=300)

        left_panel = ft.Column(
            controls=[
                ft.Text("Métadonnées", size=20, weight=ft.FontWeight.BOLD),
                author_field,
                album_field,
                date_field,
                genre_field,
            ],
            spacing=10,
        )

        right_panel = ft.Column(
            controls=[
                ft.Text("Informations", size=20, weight=ft.FontWeight.BOLD),
                name_field,
            ],
            spacing=10,
        )

        # Main horizontal layout with two panels
        panels_row = ft.Row(
            controls=[left_panel, right_panel],
            spacing=20,
            alignment=ft.MainAxisAlignment.CENTER,
        )
        self.page.floating_action_button = download_btn = ft.FloatingActionButton(
            icon=ft.Icons.CHECK,
        )

        main_column = ft.Column(
            controls=[
                ft.Text("Informations vidéo", size=24, weight=ft.FontWeight.BOLD),
                panels_row,
            ],
            spacing=20,
        )

        self.page.add(main_column)


    def accueil_page(self) -> None:
        self.page.clean()

        progress_bar = ft.ProgressBar(width=400, visible=False)
        status_text = ft.Text()
        url_field = ft.TextField(
            label="URL YouTube (vidéo ou playlist)",
            width=400,
            autofocus=True,
        )
        def on_url_input_change() -> None:
            current_url = url_field.value

            if current_url == "":
                return
            download_btn.disabled = not is_valide_url(current_url)

        def is_playlist(url: str) -> bool:
            return "playlist" in url or "?list" in url

        def is_valide_url(url: str) -> bool:
            return re.match(r"https://(www|music)\.youtube\.com/(playlist|watch)", url.strip()) != None

        def set_status(text: str) -> None:
            status_text.value = text
            print(text)
            self.page.update()

        async def download_video(url: str) -> YouTube | None:
            yt_object = YouTube(url)
            title: str = yt_object.title               # TODO Trouver où mettre ces informations
            album_title: str = "default album title"   # TODO Trouver où mettre ces informations
            album_author: str = yt_object.author       # TODO Trouver où mettre ces informations
            tracknumber: int = 0                       # TODO Trouver où mettre ces informations
            album_date: int = 0                        # TODO Trouver où mettre ces informations

            video = Video(yt_object, Titre(title, tracknumber, Album(album_title, album_author, album_date)))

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

        async def on_download_click(e):
            url = url_field.value.strip()
            if not url:
                return set_status("Veuillez entrer une URL")

            progress_bar.visible = True

            try:
                if is_playlist(url):
                    set_status("Récupération de la playlist...")

                    playlist = Playlist(url)
                    videos = list(playlist.videos)
                    total = len(videos)
                    downloaded = 0
                    skipped = 0

                    set_status(f"Playlist: {playlist.title}\n{total} vidéo(s) à télécharger")

                    for i, video in enumerate(videos, 1):
                        prefix = f"[{i}/{total}] "
                        try:
                            if await download_video(video.watch_url):
                                downloaded += 1
                                set_status(f"{prefix}✓ {yt.title[:35]}" if (yt := video) else status_text.value)
                            else:
                                skipped += 1
                                set_status(f"{prefix}Téléchager avec succes !")
                            await asyncio.sleep(0.5)
                        except Exception:
                            skipped += 1
                            set_status(f"{prefix}Ignorée: accès restreint")

                    set_status(f"Playlist terminée !\n{downloaded}/{total} téléchargé(s), {skipped} ignorée(s)")
                else:
                    rep = await download_video(url)
                    if rep:
                        set_status(f"Téléchargé: {rep.title}")
                    else:
                        set_status("Aucun flux audio disponible ou vidéo restreinte")

            except Exception as ex:
                set_status(f"Erreur: {str(ex)}")

            progress_bar.visible = False
            self.page.update()

        def on_open_folder_click(e):
            os.startfile(DOWNLOAD_PATH)

        download_btn = ft.ElevatedButton(
            content=ft.Text("Télécharger l'audio"),
            icon=ft.Icons.AUDIO_FILE,
            on_click=on_download_click,
            disabled=True
        )
        url_field.on_change = on_url_input_change

        self.page.add(
            ft.Column(
                controls=[
                    ft.Text("YouTube Downloader", size=30, weight=ft.FontWeight.BOLD),
                    url_field,
                    download_btn,
                    ft.ElevatedButton(
                        content=ft.Text("Ouvrir le dossier"),
                        icon=ft.Icons.FOLDER_OPEN,
                        on_click=on_open_folder_click,
                    ),
                    progress_bar,
                    status_text,
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=20,
            )
        )


if __name__ == "__main__":
    ft.run(App)