import os

from yt_dlp import YoutubeDL

def download_multiple_videos(video_dict, output_folder="data"):
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
        
    for custom_name, video_url in video_dict.items():
        print("-" * 50)
        print(f"İndiriliyor: {custom_name} -> {video_url}")
        
        #en iyi mp4 kalitesini secmeye yarar
        ydl_opts = {
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            'outtmpl': os.path.join(output_folder, f"{custom_name}.%(ext)s"),
            'quiet': True, #konsolun log ile dolmasını engeller
        }
        
        try:
            with YoutubeDL(ydl_opts) as ydl:
                ydl.download([video_url])
            print(f" {custom_name} başarıyla indirildi!")
        except Exception as e:
            print(f" {custom_name} indirilirken hata oluştu: {e}")
            
    print("-" * 50)
    print("Tüm indirme işlemleri tamamlandı")
    

#linkler
video_links = {
    "kaza_1": "https://youtu.be/sSTCKO3VczU?si=1vg3g9pzzMnUjyn-",
    "kaza_2": "https://youtu.be/KTnGZ37sZqM?si=JTscXlnRvjrRZqdn",
    "near_miss_1": "https://youtu.be/pLjVBBW_g7c?si=7e_MvKYk2C55VUJV",
    "near_miss_2": "https://youtu.be/5mfvBvrG4_k?si=DJI6Mi69PF3I10Gb",   
    "normal_akis_1": "https://youtu.be/lHtMvKV-_lw?si=PsruC0VB3zQKFDDc"
}


download_multiple_videos(video_links)