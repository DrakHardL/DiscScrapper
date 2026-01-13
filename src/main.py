import flet as ft
import asyncio
import os
from pathlib import Path
from pytubefix import YouTube


def main(page: ft.Page):
    page.title = "YouTube Downloader"
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.vertical_alignment = ft.MainAxisAlignment.CENTER

    url_field = ft.TextField(
        label="URL YouTube",
        width=400,
        autofocus=True,
    )

    progress_bar = ft.ProgressBar(width=400, visible=False)
    status_text = ft.Text()
    download_path = str(Path.home() / "Downloads")

    async def on_download_click(e):
        url = url_field.value.strip()
        if not url:
            status_text.value = "Veuillez entrer une URL"
            page.update()
            return

        progress_bar.visible = True
        status_text.value = "Récupération des informations..."
        page.update()

        try:
            yt = YouTube(url)
            audio_stream = yt.streams.get_audio_only()

            if audio_stream:
                status_text.value = "Téléchargement de l'audio en cours..."
                page.update()

                await asyncio.to_thread(audio_stream.download, download_path)

                status_text.value = f"✓ Téléchargé: {yt.title}\nEmplacement: {download_path}"
            else:
                status_text.value = "Aucun flux audio disponible"
        except Exception as ex:
            status_text.value = f"Erreur: {str(ex)}"

        progress_bar.visible = False
        page.update()

    def on_open_folder_click(e):
        os.startfile(download_path)

    page.add(
        ft.Column(
            controls=[
                ft.Text("YouTube Downloader", size=30, weight=ft.FontWeight.BOLD),
                url_field,
                ft.ElevatedButton(
                    content=ft.Text("Télécharger l'audio"),
                    icon=ft.Icons.AUDIO_FILE,
                    on_click=on_download_click,
                ),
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


ft.run(main)
