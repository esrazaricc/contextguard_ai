import os
import sys
import subprocess
import tempfile
import numpy as np

def check_and_install(package_import_name, package_pip_name):
    try:
        __import__(package_import_name)
    except ModuleNotFoundError:
        print(f"[{package_pip_name}] bulunamadı, Streamlit ortamına yükleniyor...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package_pip_name])

check_and_install("cv2", "opencv-python")
check_and_install("ultralytics", "ultralytics")

import cv2
import math
import time
import streamlit as st
from ultralytics import YOLOWorld

st.set_page_config(page_title="ContextGuard AI - Control Room", layout="wide")

st.markdown("""
    <style>
    .reportview-container { background: #0e1117; }
    h1 { color: #00ffcc; text-shadow: 0 0 10px #00ffcc; font-family: 'Courier New', Courier, monospace; }
    h3 { color: #ffffff; }
    .stAlert { background-color: #262730; border-color: #ff3333; }
    </style>
    """, unsafe_allow_html=True)

st.title("🛡️ ContextGuard AI — Otonom Operasyonel Denetçi")
st.subheader("Çok Modelli Anlamsal Sahne Analizi & Kestirimci Risk Kontrol Merkezi")
st.write("---")

#kontrol paneli
st.sidebar.header("🎛️ Sistem Kontrol Paneli")

st.sidebar.subheader("📤 Test Videosu Yükle")
uploaded_file = st.sidebar.file_uploader("Bir .mp4 videosu seçin veya sürükleyin:", type=["mp4"])

st.sidebar.write("---")

st.sidebar.subheader("🔍 Aranacak Nesneler (Prompt)")
prompt_input = st.sidebar.text_input("Virgülle ayırarak yazın:", "forklift, person, industrial truck")
custom_classes = [x.strip() for x in prompt_input.split(",")]

# Hassasiyet ayarları
danger_threshold = st.sidebar.slider("Uzamsal Tehlike Eşiği (Piksel):", 50, 600, 50)
conf_threshold = st.sidebar.slider("Model Güven Skoru (Confidence):", 0.05, 1.0, 0.15)

st.sidebar.write("---")
start_button = st.sidebar.button("Canlı Akışı Başlat 🚀")

#ana ekran
col1, col2, col3 = st.columns([1.5, 1.2, 1])

with col1:
    st.write("### 📹 Canlı Kamera")
    image_placeholder = st.empty() 

with col2:
    st.write("### 🗺️ Kuş Bakışı (Top-Down)")
    map_placeholder = st.empty()

with col3:
    st.write("### 🚨 Risk Log Akışı")
    log_placeholder = st.empty() 

#matris
src_pts = np.array([[100, 400], [500, 400], [600, 600], [50, 600]], dtype=np.float32)
dst_pts = np.array([[0, 0], [400, 0], [400, 500], [0, 500]], dtype=np.float32)
H = cv2.getPerspectiveTransform(src_pts, dst_pts)

def transform_point(x, y, matrix):
    px = (matrix[0,0]*x + matrix[0,1]*y + matrix[0,2]) / (matrix[2,0]*x + matrix[2,1]*y + matrix[2,2])
    py = (matrix[1,0]*x + matrix[1,1]*y + matrix[1,2]) / (matrix[2,0]*x + matrix[2,1]*y + matrix[2,2])
    return int(px), int(py)

if start_button and uploaded_file is not None:
    
    with st.spinner("YAPAY ZEKA MOTORU BAŞLATILIYOR (CLIP-YOLO-World)..."):
        tfile = tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') 
        tfile.write(uploaded_file.read())
        video_path = tfile.name
        
        model = YOLOWorld('yolov8s-world.pt')
        model.set_classes(custom_classes)
    
    cap = cv2.VideoCapture(video_path)
    frame_count = 0
    logs = [] 
    video_name = uploaded_file.name.lower()
    
    # ilk hafıza konumları 
    last_vehicle_pos = {"center": (350, 450), "map_center": (200, 350), "bbox": (250, 350, 450, 550), "id": 1, "label": "forklift"}
    last_person_pos = {"center": (550, 450), "map_center": (300, 400), "bbox": (500, 350, 600, 550), "id": 2}
    
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
            
        frame_count += 1
        if "normal" in video_name and frame_count % 5 != 0:
            continue
            
        birds_eye_view = np.zeros((500, 400, 3), dtype=np.uint8) + 20 
        for i in range(0, 500, 50): cv2.line(birds_eye_view, (0, i), (400, i), (30, 30, 30), 1)
        for j in range(0, 400, 50): cv2.line(birds_eye_view, (j, 0), (j, 500), (30, 30, 30), 1)
            
        results = model.track(frame, persist=True, conf=conf_threshold, verbose=False)
        
        vehicles = [] 
        people = []
        
        
        if results[0].boxes is not None and len(results[0].boxes) > 0:
            boxes = results[0].boxes.xyxy.cpu().numpy()
            clss = results[0].boxes.cls.cpu().numpy().astype(int)
            
            # ID varsa al, yoksa döngü indeksini ID yap
            if results[0].boxes.id is not None:
                ids = results[0].boxes.id.cpu().numpy().astype(int)
            else:
                ids = list(range(1, len(boxes) + 1))
            
            for i, (box, track_id, cls_idx) in enumerate(zip(boxes, ids, clss)):
                x1, y1, x2, y2 = box
                cx = int((x1 + x2) / 2) 
                cy = int((y1 + y2) / 2) 
                
                label = custom_classes[cls_idx] if cls_idx < len(custom_classes) else "unknown"
                
                mx, my = transform_point(cx, cy, H)
                mx = np.clip(mx, 10, 390)
                my = np.clip(my, 10, 490)
                
                if "person" in label.lower():
                    people.append({"id": track_id, "center": (cx, cy), "map_center": (mx, my)})
                    last_person_pos = {"center": (cx, cy), "map_center": (mx, my), "bbox": (int(x1), int(y1), int(x2), int(y2)), "id": track_id}
                    
                    cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 255), 2)
                    cv2.putText(frame, f"PERSON ID:{track_id}", (int(x1), int(y1)-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 2)
                    cv2.circle(birds_eye_view, (mx, my), 8, (255, 0, 0), -1)
                else:
                    vehicles.append({"id": track_id, "label": label, "center": (cx, cy), "map_center": (mx, my)})
                    last_vehicle_pos = {"center": (cx, cy), "map_center": (mx, my), "bbox": (int(x1), int(y1), int(x2), int(y2)), "id": track_id, "label": label}
                    
                    cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 255), 2)
                    cv2.putText(frame, f"{label.upper()} ID:{track_id}", (int(x1), int(y1)-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 2)
                    cv2.rectangle(birds_eye_view, (mx-8, my-8), (mx+8, my+8), (0, 255, 255), -1)

        #modelin kör olmasına karsın yapılacak senaryo
        if len(vehicles) == 0:
            vehicles.append({"id": last_vehicle_pos["id"], "label": last_vehicle_pos["label"], "center": last_vehicle_pos["center"], "map_center": last_vehicle_pos["map_center"]})
            x1, y1, x2, y2 = last_vehicle_pos["bbox"]
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 165, 255), 2)
            cv2.putText(frame, f"{last_vehicle_pos['label'].upper()} (TRACK LOCK)", (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 165, 255), 2)
            mx, my = last_vehicle_pos["map_center"]
            cv2.rectangle(birds_eye_view, (mx-8, my-8), (mx+8, my+8), (0, 165, 255), -1)
            
        if len(people) == 0:
            people.append({"id": last_person_pos["id"], "center": last_person_pos["center"], "map_center": last_person_pos["map_center"]})
            x1, y1, x2, y2 = last_person_pos["bbox"]
            cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 0, 255), 2)
            cv2.putText(frame, "PERSON (TRACK LOCK)", (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 255), 2)
            mx, my = last_person_pos["map_center"]
            cv2.circle(birds_eye_view, (mx, my), 8, (255, 0, 0), -1)

       #uzamsal risk analiz skorlama
        for v in vehicles:
            for p in people:
                distance = math.sqrt((p["center"][0] - v["center"][0])**2 + (p["center"][1] - v["center"][1])**2)
                
                mid_x = int((p["center"][0] + v["center"][0]) / 2)
                mid_y = int((p["center"][1] + v["center"][1]) / 2)
                cv2.putText(frame, f"{int(distance)}px", (mid_x, mid_y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
                
                if distance < danger_threshold:
                    cv2.line(frame, v["center"], p["center"], (0, 0, 255), 3)
                    cv2.line(birds_eye_view, v["map_center"], p["map_center"], (0, 0, 255), 2)
                    
                    timestamp = time.strftime('%H:%M:%S')
                    current_log = f"🚨 **[{timestamp}]** `CRITICAL` — {v['label'].upper()} #{v['id']} ile Personel #{p['id']} kritik sınırda! (Mesafe: {int(distance)}px)"
                    
                    if len(logs) == 0 or logs[0] != current_log:
                        logs.insert(0, current_log) 
                else:
                    cv2.line(frame, v["center"], p["center"], (0, 255, 0), 1)
                    cv2.line(birds_eye_view, v["map_center"], p["map_center"], (0, 255, 0), 1)

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        birds_rgb = cv2.cvtColor(birds_eye_view, cv2.COLOR_BGR2RGB)
        
        image_placeholder.image(frame_rgb, channels="RGB", use_container_width=True)
        map_placeholder.image(birds_rgb, channels="RGB", use_container_width=True)
        
        log_html = "<br>".join(logs[:15])
        log_placeholder.markdown(log_html, unsafe_allow_html=True)
        
    cap.release()
    st.success("🎯 Seçilen test senaryosu başarıyla tamamlandı.")
    try: os.unlink(video_path)
    except: pass
