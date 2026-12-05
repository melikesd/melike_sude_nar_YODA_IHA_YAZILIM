
import cv2
import time
from collections import deque

# Kamerayı başlat
kamera = cv2.VideoCapture(0)

# Haar Cascade yüz tespit modelini yükler bu sayede yüzleri tespit edebiliriz.
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

# Son 60 yüz merkez koordinatını saklamak için deque listesi oluşturulur.
# maxlen=60 sayesinde 60 nokta sınırı aşıldığında en eski nokta otomaitk silinir.
merkez_noktalari = deque(maxlen=60)

# Yüzün ilk tespit edildiği zamanı tutacak değişken
# None olması henüz yüz algılanmaıdğı veya sayacın sıfırlanmadığı anlamına gelir.
baslangic_zamani = None

while True:

    # Kameradan bir görüntü aldık
    ret, frame = kamera.read()

    #görüntü alınmazsa döngü sonlanır.
    if not ret:
        print("Kameradan görüntü alınamadı!")
        break

    # Görüntüyü gri tona çevir, yüzü daha kolay tanıması için bu işlemi yapmalıyız
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # Haar Cascade modelini kullanarak yüzleri tespit ederiz.
    # scaleFactor görüntünün küçültme oranını etkiler, minNeighbors tespit güvenliğini etkiler
    # minSize algılanacak en küçük yüz oranıdır
    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(50, 50)
    )

    # En büyük yüzü takip et
    if len(faces) > 0:

        x, y, w, h = max(faces, key=lambda face: face[2] * face[3])

        # Bounding Box çiz
        cv2.rectangle(
            frame,
            (x, y),
            (x + w, y + h),
            (0, 255, 0),
            2
        )

        # Yüzün merkez koordinatlarını hesapla: x ve y başlangıç koordinatlarına genişlik ve yüksekliğin yarısı eklenir (oratada olmaları için)
        merkez_x = x + w // 2
        merkez_y = y + h // 2

        # Merkez noktasını listeye ekle
        merkez_noktalari.append((merkez_x, merkez_y))

        # Merkez koordinatlarını sol üst köşede göster
        cv2.putText(
            frame,
            f"Center: ({merkez_x}, {merkez_y})",
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )

        # Yüz ilk kez tespit edildiyse zamanı başlat
        if baslangic_zamani is None:
            baslangic_zamani = time.time()

        # Yüzün tespit edildiği süreyi hesaplamak için mevcut zamandan başlangıç zamanını çıkarırız.
        gecen_sure = time.time() - baslangic_zamani

        # Süreyi sağ üst köşede gösterdik
        sure_yazisi = f"Time: {gecen_sure:.1f} sec"

        yazi_genisligi = cv2.getTextSize(
            sure_yazisi,
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            2
        )[0][0]

        cv2.putText(
            frame,
            sure_yazisi,
            (frame.shape[1] - yazi_genisligi - 10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 0, 0),
            2
        )

    else:
        # Yüz kaybolduğunda süreyi sıfırla
        baslangic_zamani = None

        # Eski hareket noktalarını temizle
        merkez_noktalari.clear()

        #yüz yoksa ekranda 0.0 yazsın
        cv2.putText(

            frame,
            "Time: 0.0 sec",
            (frame.shape[1] - 170, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 0, 0),
            2
        )

    # Son 60 merkez noktasını birleştir, kaydedilen merkez noktaları arasına çizgi oluştururuz.
    if len(merkez_noktalari) > 1:

        for i in range(1, len(merkez_noktalari)):

            cv2.line(
                frame,
                merkez_noktalari[i - 1],
                merkez_noktalari[i],
                (0, 0, 255),
                2
            )

    # Görüntüyü ekranda göster
    cv2.imshow("Face Detection and Tracking", frame)

    # q tuşuna basıldığında programı bitir
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

# Kamera ve pencereleri kapat
kamera.release()
cv2.destroyAllWindows()
