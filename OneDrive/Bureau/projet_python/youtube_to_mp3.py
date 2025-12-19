
# import yt_dlp

# def download_youtube_mp3(url):
#     ydl_opts = {
#         'format': 'bestaudio/best',
#         'postprocessors': [{
#             'key': 'FFmpegExtractAudio',
#             'preferredcodec': 'mp3',
#             'preferredquality': '192',
#         }],
#         'outtmpl': '%(title)s.%(ext)s',
#         'noplaylist': True,
#     }
    
#     try:
#         with yt_dlp.YoutubeDL(ydl_opts) as ydl:
#             ydl.download([url])
#         print("Téléchargement et conversion en MP3 terminés avec succès !")
#     except Exception as e:
#         print(f"Une erreur s'est produite : {str(e)}")

# if __name__ == "__main__":
#     video_url = input("Collez le lien de la vidéo YouTube : ")
#     download_youtube_mp3(video_url)






    
import yt_dlp

lien = input("Collez le lien YouTube : ")

ydl_opts = {
    'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
    'outtmpl': '%(title)s.%(ext)s',
    'merge_output_format': 'mp4',
    # Désactiver le merge si ffmpeg n'est pas disponible
    'prefer_free_formats': True,
    'noplaylist': True,  # Pour éviter les playlists
}

try:
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([lien])
    print("Téléchargement terminé avec succès !")
except Exception as e:
    print(f"Erreur : {e}")