#twocamera_3hours_recording

import time
from arena_api.system import system
from arena_api.__future__.save import Recorder
from arena_api.enums import PixelFormat

# === Kullanıcı Ayarları ===
RECORD_SECONDS = 12000    #10800=3h
FPS = 10.0
WIDTH, HEIGHT = 3240, 2890
OUTPUT_VIDEO_1 = r'D:\3.set_PRE\10fps_12000_POST_3.6_nest1_code_video_cam1TRT.mp4'
OUTPUT_VIDEO_2 = r'D:\3.set_PRE\10fps_12000_POST_3.6_nest2_code_video_cam2TRI.mp4'
#OUTPUT_VIDEO_1 = r'D:\2.set_POST\10fps_12000_POST_3.4_nest1_pos_code_video_cam1TRT.mp4'
#OUTPUT_VIDEO_2 = r'D:\2.set_POST\10fps_12000_POST_3.4_nest2_neg_code_video_cam2TRI.mp4'
#OUTPUT_VIDEO_1 = r'\\Gfs05\g15\410SERV\AG0 McMahon\Özge\EXPERIMENT\SET2\PRE\10fps_10860_POST_3.2_nest1_code_video_cam1.mp4'
#OUTPUT_VIDEO_2 = r'\\Gfs05\g15\410SERV\AG0 McMahon\Özge\EXPERIMENT\SET2\PRE\10fps_10860_POST_3.2_nest2_code_video_cam2.mp4'
def get_two_devices():
    tries = 0
    while tries < 5:
        devices = system.create_device()
        if devices and len(devices) >= 2:
            print("2 kamera bulundu.")
            return devices[:2]
        print(f"{tries+1}. deneme: 2 kamera bekleniyor...")
        time.sleep(2)
        tries += 1
    raise Exception("2 kamera bulunamadı.")

def setup_device(device):
    nodemap = device.nodemap
    tl_stream = device.tl_stream_nodemap

    tl_stream['StreamAutoNegotiatePacketSize'].value = True
    tl_stream['StreamPacketResendEnable'].value = True

    nodemap['Width'].value = WIDTH
    nodemap['Height'].value = HEIGHT
    nodemap['PixelFormat'].value = PixelFormat.BayerRG8
    nodemap['AcquisitionMode'].value = 'Continuous'
    nodemap['AcquisitionFrameRateEnable'].value = True
    nodemap['AcquisitionFrameRate'].value = FPS

def record(device, output_name, duration_secs):
    nodemap = device.nodemap
    recorder = Recorder(WIDTH, HEIGHT, FPS, threaded=True)
    recorder.codec = ('h264', 'mp4', 'bgr8')
    recorder.pattern = output_name

    recorder.open()
    print(f"{output_name} kaydı başladı.")
    start_time = time.time()

    with device.start_stream():
        while (time.time() - start_time) < duration_secs:
            buffer = device.get_buffer()
            recorder.append(buffer)
            device.requeue_buffer(buffer)

    recorder.close()
    print(f"{output_name} kaydı tamamlandı. Kaydedilen dosya: {recorder.saved_videos[-1]}")

def main():
    devices = get_two_devices()
    dev1, dev2 = devices[0], devices[1]
    setup_device(dev1)
    setup_device(dev2)

    # İki kamerayı paralel kayda başlat
    import threading
    t1 = threading.Thread(target=record, args=(dev1, OUTPUT_VIDEO_1, RECORD_SECONDS))
    t2 = threading.Thread(target=record, args=(dev2, OUTPUT_VIDEO_2, RECORD_SECONDS))

    t1.start()
    t2.start()
    t1.join()
    t2.join()

    system.destroy_device()
    print("Tüm cihazlar kapatıldı.")

if __name__ == "__main__":
    print("=== İki Kameralı Kayıt Başlatılıyor ===")
    main()
    print("=== Kayıt Tamamlandı ===")
