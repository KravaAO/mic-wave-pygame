from pygame import *
import sounddevice as sd
import scipy.io.wavfile as wav 

fs = 44100        
chunk = 1024      
width, height = 800, 400


recording = None 
is_recording = False
voice_file = "my_voice.wav"
minus_track = "MinusDuHast.mp3"

init()
screen = display.set_mode((width, height))
display.set_caption("Live Audio (Mic)")
clock = time.Clock()
#djjhd

font.init()
font_big = font.SysFont("Arial", 35)

btn_rect = Rect(425, 280, 250, 80)
rect_color = "white"
btn_text = "ЗАПИС"

# Початкові дані — масив нулів (ще немає звуку)
data = [0.0] * chunk

# === Функція, яку викликає sounddevice, коли приходить нова порція звуку ===
def audio_callback(indata, frames, time_info, status):
    global data
    if status:
        print(status)  # Якщо є помилки або попередження, виводимо їх
    # Перетворюємо отриманий звук у список і масштабуємо під висоту екрану
    data = [sample * (height // 2) for sample in indata[:, 0].tolist()]

# === Запуск потоку з мікрофона ===
stream = sd.InputStream(
    callback=audio_callback,  # Функція для отримання аудіо
    channels=1,               # Один канал (моно)
    samplerate=fs,             # Частота дискретизації
    blocksize=chunk,           # Розмір буфера (chunk)
    dtype='float32'            # Тип даних (числа з плаваючою комою)
)
stream.start()

def start_voice_record():
    global recording
    recording = sd.rec(int(fs * 5),
                       samplerate=fs,
                       channels=1,
                       dtype="int16")

    
def stop_voice_record():
    global recording
    sd.stop()
    if recording is not None:
        wav.write(voice_file, fs, recording)

def play_song_and_voice_together():
    mixer.music.load(minus_track)
    mixer.music.play()
    voice_sound = mixer.Sound(voice_file)
    voice_sound.play()



running = True
while running:
    for e in event.get():
        if e.type == QUIT:
            running = False
        if e.type == MOUSEBUTTONDOWN:
            if btn_rect.collidepoint(e.pos): # e.pos = (100, 200)
                if not recording:
                    rect_color = "red"
                    btn_text = "СТОП"
                    is_recording = True
                    mixer.music.load(minus_track)
                    mixer.music.play()
                    start_voice_record()
                else:
                    rect_color = "white"
                    btn_text = "ЗАПИС"
                    is_recording = False
                    stop_voice_record()
                    play_song_and_voice_together()



    screen.fill((0, 0, 0))

    # Готуємо список точок для малювання хвилі
    points = []
    for i, sample in enumerate(data):
        x = int(i * width / chunk)          # Позиція X для точки
        y = int(height / 2 + sample)        # Позиція Y для точки
        points.append((x, y))               # Додаємо точку в список

    # Малюємо лінію по точках, якщо їх більше однієї
    if len(points) > 1:
        draw.lines(screen, (0, 255, 0), False, points, 2)

    draw.rect(screen, rect_color, btn_rect)
    text_surface = font_big.render(btn_text, True, "black")
    screen.blit(text_surface, (btn_rect.x + 50, btn_rect.y + 25))

    display.update()
    clock.tick(60)

stream.stop()
quit()

