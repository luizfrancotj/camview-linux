import time

import av
from PySide6.QtCore import QThread, Signal
from PySide6.QtGui import QImage


class StreamWorker(QThread):
    frame_ready = Signal(QImage)
    status_changed = Signal(str)
    error_occurred = Signal(str)

    def __init__(self, url: str, parent=None) -> None:
        super().__init__(parent)
        self.url = url
        self._running = True

    def stop(self) -> None:
        self._running = False
        self.wait(2500)

    def run(self) -> None:
        while self._running:
            container = None
            try:
                self.status_changed.emit("Conectando…")
                container = av.open(
                    self.url,
                    mode="r",
                    options={
                        "rtsp_transport": "tcp",
                        "stimeout": "5000000",
                        "max_delay": "500000",
                    },
                    timeout=5,
                )
                video_stream = next(
                    (stream for stream in container.streams if stream.type == "video"),
                    None,
                )
                if video_stream is None:
                    raise RuntimeError("O stream não possui faixa de vídeo.")

                video_stream.thread_type = "AUTO"
                self.status_changed.emit("Online")
                for frame in container.decode(video_stream):
                    if not self._running:
                        break
                    image = frame.to_image().convert("RGB")
                    data = image.tobytes("raw", "RGB")
                    qimage = QImage(
                        data,
                        image.width,
                        image.height,
                        image.width * 3,
                        QImage.Format.Format_RGB888,
                    ).copy()
                    self.frame_ready.emit(qimage)

                if self._running:
                    self.status_changed.emit("Stream encerrado")
            except Exception as exc:
                if self._running:
                    self.error_occurred.emit(str(exc))
                    self.status_changed.emit("Reconectando…")
            finally:
                if container is not None:
                    try:
                        container.close()
                    except Exception:
                        pass

            if self._running:
                for _ in range(20):
                    if not self._running:
                        break
                    time.sleep(0.25)
