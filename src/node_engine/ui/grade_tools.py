import colorsys
import numpy as np
from PySide6.QtCore import Qt, QPointF, QRectF, QTimer, Signal
from PySide6.QtGui import QColor, QPainter, QImage, QPixmap, QPen, QPainterPath
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QComboBox,
    QLabel,
    QPushButton,
)


class Wheel(QWidget):
    changed = Signal(object)
    started = Signal()

    def __init__(self, label):
        super().__init__()
        self.label = label
        self.setMinimumSize(85, 106)
        self.mark = QPointF()
        y, x = np.mgrid[-1:1:160j, -1:1:160j]
        angle = np.arctan2(y, x) / (np.pi * 2)
        r = np.hypot(y, x)
        rgb = np.stack(
            [
                1 - r + r * np.clip(abs((angle * 6 + i) % 6 - 3) - 1, 0, 1)
                for i in (0, 4, 2)
            ],
            axis=2,
        )
        img = np.ascontiguousarray(np.dstack([rgb, r <= 1]).clip(0, 1) * 255, np.uint8)
        self.pix = QPixmap.fromImage(
            QImage(img.data, 160, 160, 640, QImage.Format_RGBA8888)
        )

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        self.radius = max(8, min(self.width() - 12, self.height() - 28) / 2)
        self.center = QPointF(self.width() / 2, (self.height() - 20) / 2)
        r = self.radius
        p.drawPixmap(
            QRectF(self.center.x() - r, self.center.y() - r, 2 * r, 2 * r),
            self.pix,
            QRectF(self.pix.rect()),
        )
        p.setPen(QPen(QColor("#11151a"), 4))
        p.drawEllipse(self.center + self.mark * r, 5, 5)
        p.setPen(QPen(Qt.white, 1.5))
        p.drawEllipse(self.center + self.mark * r, 5, 5)
        p.drawText(
            0, self.height() - 21, self.width(), 20, Qt.AlignCenter, self.label.title()
        )

    def set_rgb(self, rgb):
        hue = colorsys.rgb_to_hsv(*rgb)[0] * np.pi * 2
        r = (max(rgb) - min(rgb)) / 0.65
        self.mark = QPointF(np.cos(hue) * r, np.sin(hue) * r)
        self.update()

    def mousePressEvent(self, e):
        self.started.emit()
        if e.button() == Qt.RightButton:
            self.changed.emit([0.0, 0.0, 0.0])
            self.set_rgb([0, 0, 0])
        else:
            self.mouseMoveEvent(e)

    def mouseMoveEvent(self, e):
        if not e.buttons() & Qt.LeftButton:
            return
        v = (e.position() - self.center) / self.radius
        self.mark = v / max(1, np.hypot(v.x(), v.y()))
        rgb = np.array(
            colorsys.hsv_to_rgb(
                np.arctan2(v.y(), v.x()) / (2 * np.pi) % 1,
                min(1, np.hypot(v.x(), v.y())),
                1.0,
            )
        )
        self.changed.emit(((rgb - rgb.mean()) * 0.65).tolist())
        self.update()


class Curve(QWidget):
    started = Signal()
    changed = Signal(object)

    def __init__(self):
        super().__init__()
        self.setMinimumHeight(175)
        self.points = [[0, 0], [1, 1]]
        self.index = None
        self.color = "#ededed"

    def point(self, x, y):
        return QPointF(9 + x * (self.width() - 18), 9 + (1 - y) * (self.height() - 18))

    def paintEvent(self, e):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor("#10141a"))
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QColor("#303944"))
        for i in np.linspace(0, 1, 5):
            p.drawLine(self.point(i, 0), self.point(i, 1))
            p.drawLine(self.point(0, i), self.point(1, i))
        p.drawLine(self.point(0, 0), self.point(1, 1))
        p.setPen(QPen(QColor(self.color), 2))
        p.setBrush(QColor(self.color))
        for i, a in enumerate(self.points):
            if i:
                p.drawLine(self.point(*self.points[i - 1]), self.point(*a))
            p.drawEllipse(self.point(*a), 4, 4)

    def mousePressEvent(self, e):
        self.started.emit()
        dist = [(self.point(*a) - e.position()).manhattanLength() for a in self.points]
        j = dist.index(min(dist))
        if e.button() == Qt.RightButton:
            if 0 < j < len(dist) - 1 and dist[j] < 16:
                self.points.pop(j)
                self.changed.emit(self.points)
                self.update()
            return
        if dist[j] > 15:
            x = max(0.002, min(0.998, (e.position().x() - 9) / (self.width() - 18)))
            j = next(i for i, a in enumerate(self.points) if a[0] > x)
            if self.points[j][0] - self.points[j - 1][0] < 0.003:
                return
            self.points.insert(j, [x, 0])
        self.index = j
        self.mouseMoveEvent(e)

    def mouseMoveEvent(self, e):
        i = self.index
        if i is None:
            return
        a = self.points[i]
        if 0 < i < len(self.points) - 1:
            a[0] = max(
                self.points[i - 1][0] + 0.001,
                min(
                    self.points[i + 1][0] - 0.001,
                    (e.position().x() - 9) / (self.width() - 18),
                ),
            )
        a[1] = max(0, min(1, 1 - (e.position().y() - 9) / (self.height() - 18)))
        self.changed.emit(self.points)
        self.update()

    def mouseReleaseEvent(self, e):
        self.index = None


class Scope(QWidget):
    def __init__(self, canvas):
        super().__init__()
        self.canvas = canvas
        self.setMinimumHeight(154)
        self.mode = "RGB histogram"
        self.clock = QTimer(self)
        self.clock.timeout.connect(self.update)
        self.clock.start(300)

    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor("#10141a"))
        buf = self.canvas.buf_a
        if buf is None:
            return
        a = buf.data[:: max(1, buf.height // 270), :: max(1, buf.width // 520), :3]
        a = np.nan_to_num(a).clip(0, 1)
        w, h = self.width() - 1, self.height() - 1
        p.setPen(QColor("#29333f"))
        for y in range(5):
            p.drawLine(0, int(h * y / 4), w, int(h * y / 4))
        if self.mode == "RGB histogram":
            for i, color in enumerate(["#ff6d78", "#58dda0", "#67afff"]):
                bins = np.log1p(np.histogram(a[..., i], bins=128, range=(0, 1))[0])
                path = QPainterPath(QPointF(0, h))
                for j, t in enumerate(bins / max(1, bins.max())):
                    path.lineTo(j * w / 127, h * (1 - t))
                p.setPen(QPen(QColor(color), 1.4))
                p.drawPath(path)
        else:
            y = a @ np.float32([0.2126, 0.7152, 0.0722])
            if self.mode == "Waveform":
                u = np.broadcast_to(np.linspace(0, 1, y.shape[1]), y.shape)
                v = y
            else:
                u = (a[..., 2] - y) / 1.8556 + 0.5
                v = (a[..., 0] - y) / 1.5748 + 0.5
            bins = np.histogram2d(
                1 - v.ravel(), u.ravel(), bins=(160, 300), range=((0, 1), (0, 1))
            )[0]
            img = np.uint8(np.clip(np.log1p(bins[..., None]) * [35, 97, 84], 0, 255))
            p.drawImage(
                self.rect(), QImage(img.data, 300, 160, 900, QImage.Format_RGB888)
            )
