"""AVK desktop pet — standalone PySide6 build.

Features the DSH plugin cannot do:
- all frames preloaded, so playback never stutters on disk I/O
- speech bubble with kaomoji
- double click performs a random action
- she turns her head toward the mouse when it comes near
- ignored for a while, she falls asleep on her own
- dropped near the top of the screen she slips out of your grip
"""
import json
import random
import sys
import time
from collections import OrderedDict
from pathlib import Path

from PySide6.QtCore import QPoint, Qt, QTimer
from PySide6.QtGui import QAction, QCursor, QFont, QPixmap
from PySide6.QtWidgets import QApplication, QInputDialog, QLabel, QMenu, QWidget

APP_NAME = "Amadeus"

BASE = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
ASSETS = BASE / "assets"

BUBBLE_H = 84

IDLE_LINES = [
    "AVK 在，等活儿 (・ω・)",
    "没事干，我待着 (￣▽￣)",
    "所以，这次要干嘛 (・_・)",
    "就等你一句话了 (｀・ω・´)",
    "手放这儿了，用不用随你 (￣ω￣)",
    "发呆中……别管我 (´•ω•`)",
    "摸鱼也是工作的一部分 (￣▽￣)ゞ",
]
PAT_LINES = ["别摸头，会长不高的 (￣^￣)", "喂——手放哪儿呢 (・_・;)", "哼，就这一次 (￣ω￣)"]
POKE_LINES = ["干嘛 (・_・)", "有事说事 (￣^￣)", "别戳了，说了别戳 (；・∀・)"]
DRAG_LINES = ["喂！放我下来 (；ﾟДﾟ)", "把我当猫了是吧 (￣^￣)", "有点晕…… (・_・;)"]
DOUBLE_LINES = ["看好了 (｀・ω・´)", "那就表演一个 (￣▽￣)", "行吧，给你看看 (・ω・)"]
NOTICE_LINES = ["嗯？(・_・)", "叫我？(￣▽￣)", "看着我干嘛 (・ω・)"]
SLEEPY_LINES = ["……有点困了 (￣ω￣)", "撑不住了，眯一会儿 (´-ω-`)", "别吵…… (￣～￣)"]
WAKE_LINES = ["唔……醒了 (・_・;)", "谁吵我 (￣^￣)", "几点了…… (´•ω•`)"]
SLIP_LINES = ["抓不住了！(；ﾟДﾟ)", "喂喂喂—— (ﾟДﾟ;)"]
ANNOYED_LINES = ["说了别摸！(￣^￣)", "再来就翻脸了 (｀・ω・´)", "手拿开 (；・∀・)"]
FEED_LINES = [
    "给我的？……那我就不客气了 (￣ω￣)",
    "咖啡的话，勉强收下 (・ω・)",
    "哎，还挺懂事 (｀・ω・´)",
    "（小声）谢谢 (´•ω•`)",
]
FULL_LINES = [
    "吃不下了……真的 (￣▽￣)",
    "肚子满了，别塞了 (・_・;)",
    "你再喂就成球了 (；・∀・)",
]
FEED_NAMES = {"coffee": "咖啡", "pudding": "布丁", "whatever": "随便什么"}
NIGHT_LINES = [
    "这么晚了还不睡？(￣ω￣)",
    "喂，明天不用早起吗 (・_・)",
    "我困了……你也早点睡 (´-ω-`)",
    "熬夜会变丑的 (￣^￣)",
    "陪你到这儿，我眯一会儿 (￣～￣)",
]
GOODNIGHT_LINES = [
    "晚安 (￣ω￣)",
    "那我先睡了，你也别熬 (´-ω-`)",
    "晚安，明天见 (・ω・)",
]
ANGRY_HELPER = [
    "我才不是助手！(￣^￣)",
    "助手？你把我当什么了 (；・∀・)",
    "再说一次试试 (｀・ω・´)",
]
PLEASED_NAME = [
    "……这才像话 (￣ω￣)",
    "叫我名字就对了 (・ω・)",
    "嗯，记住了 (｀・ω・´)",
]
SHY_LINES = [
    "……随你怎么说 (￣ω￣)",
    "突、突然说这个干嘛 (・_・;)",
    "哼，差不多得了 (´•ω•`)",
]

BIG_ACTIONS = ["yawn", "big_stretch", "wave", "drink", "cross_arms", "sleep", "wakeup", "hips_sigh"]


class PetWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.manifest = json.loads((ASSETS / "pet-manifest.json").read_text(encoding="utf-8"))
        self.w = int(self.manifest.get("baseSize", 412))
        self.h = int(self.manifest.get("maxFrameHeight", 344))
        self.offset = BUBBLE_H

        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setFixedSize(self.w, self.h + self.offset)

        self.label = QLabel(self)
        self.label.setGeometry(0, self.offset, self.w, self.h)
        self.label.setAttribute(Qt.WA_TranslucentBackground, True)

        self.bubble = QLabel(self)
        self.bubble.setGeometry(24, 6, self.w - 48, 62)
        self.bubble.setWordWrap(True)
        self.bubble.setAlignment(Qt.AlignCenter)
        self.bubble.setFont(QFont("Microsoft YaHei UI", 13))
        self.bubble.setStyleSheet(
            "background: rgba(28,28,34,215); color: #F4F2EC;"
            "border-radius: 14px; padding: 8px 14px;"
        )
        self.bubble.hide()
        self.bubble_timer = QTimer(self)
        self.bubble_timer.setSingleShot(True)
        self.bubble_timer.timeout.connect(self.bubble.hide)

        self.clips = self.manifest["clips"]
        self.micro_pool = [n for n in (self.manifest.get("idleMicroClips") or []) if n in self.clips]
        lo_hi = (self.manifest.get("idleMicroIntervalsMs") or {}).get("normal", [2600, 6200])
        self.micro_range = (int(lo_hi[0]), int(lo_hi[1]))

        self.cache = OrderedDict()
        self.cache_max = 220
        self.preload()

        self.current = None
        self.frames = []
        self.index = 0
        self.frame_ms = 42
        self.loop = False
        self.on_done = None

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self.micro_timer = QTimer(self)
        self.micro_timer.setSingleShot(True)
        self.micro_timer.timeout.connect(self._micro)

        self._press = None
        self._origin = None
        self._moved = False
        self._pats = []
        self._last_look = 0.0
        self._last_touch = time.monotonic()
        self._asleep = False
        self._fed = []
        self.setAcceptDrops(True)

        # look at the cursor when it comes close
        self.look_timer = QTimer(self)
        self.look_timer.timeout.connect(self._watch_cursor)
        self.look_timer.start(140)

        # doze off if left alone
        self.sleep_timer = QTimer(self)
        self.sleep_timer.timeout.connect(self._check_sleep)
        self.sleep_timer.start(4000)

        # late-night nagging
        self._last_night = 0.0
        self.night_timer = QTimer(self)
        self.night_timer.timeout.connect(self._check_night)
        self.night_timer.start(60000)

        self.play("idle")
        self.schedule_micro()
        self.say(random.choice(IDLE_LINES), 4200)

    # ---- assets ----------------------------------------------------------
    def preload(self):
        """Only the always-used idle clip is warmed up. Everything else loads on
        demand into a bounded cache: keeping all 1400 frames as QPixmaps costs
        roughly 800 MB and makes the whole app freeze once Windows starts
        paging."""
        loaded = 0
        for rel in self.clips.get("idle", {}).get("frames", []):
            if self.pix(ASSETS / rel) is not None:
                loaded += 1
        print(f"[pet] warmed {loaded} idle frames (cache cap {self.cache_max})", flush=True)

    def pix(self, path):
        key = str(path)
        pm = self.cache.get(key)
        if pm is not None:
            self.cache.move_to_end(key)
            return pm
        pm = QPixmap(key)
        if pm.isNull():
            return None
        self.cache[key] = pm
        while len(self.cache) > self.cache_max:
            self.cache.popitem(last=False)
        return pm

    def prefetch(self, clip):
        """Fill the cache a few frames at a time so playback never blocks."""
        frames = list(clip.get("frames", []))
        state = {"i": 0}

        def step():
            i = state["i"]
            limit = min(i + 10, len(frames))
            while i < limit:
                self.pix(ASSETS / frames[i])
                i += 1
            state["i"] = i
            if i < len(frames):
                QTimer.singleShot(1, step)

        step()

    # ---- playback --------------------------------------------------------
    def play(self, name, on_done=None):
        clip = self.clips.get(name)
        if not clip:
            return
        self.prefetch(clip)
        self.current = name
        self.frames = clip["frames"]
        self.frame_ms = int(clip.get("frameMs", 42))
        self.loop = bool(clip.get("loop"))
        self.index = 0
        self.on_done = on_done
        self._tick()

    def _tick(self):
        if not self.frames:
            return
        if self.index >= len(self.frames):
            if self.loop:
                self.index = 0
            else:
                done, self.on_done = self.on_done, None
                if done:
                    done()
                else:
                    self.play("idle")
                return
        pm = self.cache.get(str(ASSETS / self.frames[self.index]))
        if pm is not None:
            self.label.setPixmap(pm)
        self.index += 1
        self.timer.start(self.frame_ms)

    # ---- pacing ----------------------------------------------------------
    def schedule_micro(self, soon=False):
        lo, hi = self.micro_range
        self.micro_timer.start(random.randint(900, 1800) if soon else random.randint(lo, hi))

    def _micro(self):
        if self.current != "idle" or self._asleep:
            self.schedule_micro()
            return
        if not self.micro_pool:
            self.schedule_micro()
            return
        self.play(random.choice(self.micro_pool), self._after_action)

    def _after_action(self):
        if random.random() < 0.28 and self.micro_pool and not self._asleep:
            self.micro_timer.start(random.randint(400, 900))
            return
        self.schedule_micro()

    # ---- bubble ----------------------------------------------------------
    def say(self, text, ms=3800):
        self.bubble.setText(text)
        self.bubble.setFixedWidth(self.w - 48)
        self.bubble.show()
        self.bubble_timer.start(ms)

    # ---- extra behaviour -------------------------------------------------
    def _watch_cursor(self):
        if self._asleep or self._moved or self.current != "idle":
            return
        now = time.monotonic()
        if now - self._last_look < 2.4:
            return
        center = self.geometry().center()
        pos = QCursor.pos()
        dx, dy = pos.x() - center.x(), pos.y() - center.y()
        if not (abs(dx) < 320 and abs(dy) < 300):
            return
        self._last_look = now
        if abs(dx) < 45:
            if random.random() < 0.35:
                self.say(random.choice(NOTICE_LINES), 2400)
            return
        clip = "look_l" if dx < 0 else "look_r"
        if clip in self.clips:
            self.play(clip, self._after_action)

    def _check_sleep(self, force=False):
        if self._asleep or self._moved:
            return
        if not force:
            if self.current != "idle" or time.monotonic() - self._last_touch < 75:
                return
        self._asleep = True
        self.timer.stop()
        self.micro_timer.stop()
        self.say(random.choice(SLEEPY_LINES), 3200)
        self.play("sleep", self._sleep_idle)

    def _sleep_idle(self):
        if self._asleep:
            self.play("doze", self._sleep_idle)

    def _wake(self):
        if not self._asleep:
            return
        self._asleep = False
        self._last_touch = time.monotonic()
        self.play("wakeup", self._after_action)
        self.say(random.choice(WAKE_LINES), 3000)

    # ---- night -----------------------------------------------------------
    @staticmethod
    def _is_night():
        hour = time.localtime().tm_hour
        return hour >= 22 or hour < 5

    def _check_night(self):
        if not self._is_night() or self._asleep or self._moved:
            return
        now = time.monotonic()
        if now - self._last_night < 1500:      # at most every 25 minutes
            return
        if self.current != "idle":
            return
        self._last_night = now
        self.say(random.choice(NIGHT_LINES), 5000)
        if "yawn" in self.clips:
            self.micro_timer.stop()
            self.play("yawn", self._after_action)

    def _goodnight(self):
        self._last_night = time.monotonic()
        self.micro_timer.stop()
        self.say(random.choice(GOODNIGHT_LINES), 4200)
        self._asleep = True
        self.play("sleep", self._sleep_idle)

    # ---- talking to her --------------------------------------------------
    def _talk(self):
        dlg = QInputDialog()
        dlg.setWindowTitle(APP_NAME)
        dlg.setLabelText("跟她说点什么：")
        dlg.setWindowFlag(Qt.WindowStaysOnTopHint, True)
        dlg.resize(380, 150)
        ok = dlg.exec()
        text = dlg.textValue().strip()
        dlg.deleteLater()
        if ok and text:
            self._react_to(text)

    def _react_to(self, text):
        self._last_touch = time.monotonic()
        self.micro_timer.stop()
        if any(k in text for k in ("助手", "助理", "工具人")):
            self.play("angry", self._after_action)
            self.say(random.choice(ANGRY_HELPER), 3600)
            return
        if any(k in text for k in ("红莉栖", "红莉牺", "牧濑", "Amadeus", "amadeus", "阿玛")):
            self.play("wave", self._after_action)
            self.say(random.choice(PLEASED_NAME), 3200)
            return
        if any(k in text for k in ("可爱", "好看", "喜欢你", "漂亮")):
            self.play("cross_arms", self._after_action)
            self.say(random.choice(SHY_LINES), 3200)
            return
        if any(k in text for k in ("吃", "咖啡", "饿")):
            self._feed("咖啡")
            return
        if any(k in text for k in ("睡", "晚安", "困")):
            self._goodnight()
            return
        if any(k in text for k in ("你好", "在吗", "hi", "hello", "嗨")):
            self.play("wave", self._after_action)
            self.say("在，说吧 (・ω・)", 3000)
            return
        self.play("nod", self._after_action)
        self.say("嗯……说清楚点 (・_・)", 3000)

    # ---- mouse -----------------------------------------------------------
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._wake()
            self._last_touch = time.monotonic()
            self._press = event.globalPosition().toPoint()
            self._origin = self.pos()
            self._moved = False

    def mouseMoveEvent(self, event):
        if self._press is None:
            return
        delta = event.globalPosition().toPoint() - self._press
        if not self._moved and (abs(delta.x()) > 5 or abs(delta.y()) > 5):
            self._moved = True
            self.micro_timer.stop()
            self.play("dragging")
            self.say(random.choice(DRAG_LINES), 2600)
        if self._moved:
            self.move(self._origin + delta)

    def mouseReleaseEvent(self, event):
        if self._press is None:
            return
        moved, self._press = self._moved, None
        self._last_touch = time.monotonic()
        local_y = event.position().y() - self.offset
        if moved:
            # carried up high and let go: she slips out of your grip
            if self.y() < 90:
                self.play("dragging_release", self._after_action)
                self.say(random.choice(SLIP_LINES), 2600)
            else:
                self.play("dragging_release", self._after_action)
            return
        if local_y < self.h * 0.3:
            now = time.monotonic()
            self._pats = [t for t in self._pats if now - t < 4.5] + [now]
            if len(self._pats) >= 3:
                self._pats = []
                self.play("poke", self._after_action)
                self.say(random.choice(ANNOYED_LINES), 3000)
            else:
                self.play("head_pat", self._after_action)
                self.say(random.choice(PAT_LINES), 3000)
        else:
            self.play("poke", self._after_action)
            self.say(random.choice(POKE_LINES), 3000)

    def mouseDoubleClickEvent(self, event):
        self._last_touch = time.monotonic()
        pool = [n for n in BIG_ACTIONS if n in self.clips]
        if pool:
            self.micro_timer.stop()
            self.play(random.choice(pool), self._after_action)
            self.say(random.choice(DOUBLE_LINES), 2600)

    # ---- feeding ---------------------------------------------------------
    def _feed(self, label="随便什么"):
        now = time.monotonic()
        self._fed = [t for t in self._fed if now - t < 45] + [now]
        self._last_touch = now
        if self._asleep:
            self._wake()
        if len(self._fed) > 3:
            self.play("poke", self._after_action)
            self.say(random.choice(FULL_LINES), 3200)
            return
        self.micro_timer.stop()
        self.play("drink", self._after_action)
        self.say(f"{random.choice(FEED_LINES)}", 3200)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls() or event.mimeData().hasText():
            event.acceptProposedAction()
            self.say("这是给我的？(・_・)", 2000)

    def dropEvent(self, event):
        mime = event.mimeData()
        name = "随便什么"
        if mime.hasUrls() and mime.urls():
            name = Path(mime.urls()[0].toLocalFile()).name or name
        event.acceptProposedAction()
        self._feed(name)

    def contextMenuEvent(self, event):
        menu = QMenu(self)
        top = QAction("总在最前", self, checkable=True)
        top.setChecked(bool(self.windowFlags() & Qt.WindowStaysOnTopHint))
        top.toggled.connect(self._toggle_top)
        menu.addAction(top)
        feed = menu.addMenu("投喂")
        feed.addAction("咖啡", lambda: self._feed("咖啡"))
        feed.addAction("布丁", lambda: self._feed("布丁"))
        feed.addAction("随便什么", lambda: self._feed("随便什么"))
        menu.addAction(APP_NAME, lambda: None).setEnabled(False)
        menu.addSeparator()
        menu.addAction("跟她说话…", self._talk)
        menu.addAction("叫她「助手」", lambda: self._react_to("助手"))
        menu.addAction("说句话", lambda: self.say(random.choice(IDLE_LINES), 4200))
        menu.addAction("让她睡", lambda: self._check_sleep(True))
        menu.addAction("晚安", self._goodnight)
        menu.addSeparator()
        menu.addAction("退出", self.close)
        menu.exec(event.globalPos())

    def _toggle_top(self, on):
        flags = self.windowFlags()
        flags = (flags | Qt.WindowStaysOnTopHint) if on else (flags & ~Qt.WindowStaysOnTopHint)
        self.setWindowFlags(flags)
        self.show()


def main():
    app = QApplication(sys.argv)
    # the pet lives in a Qt.Tool window, which Qt does not count as a "window",
    # so without this the app quits as soon as a dialog closes
    app.setQuitOnLastWindowClosed(False)
    pet = PetWindow()
    pet.setWindowTitle(APP_NAME)
    area = app.primaryScreen().availableGeometry()
    pet.move(area.width() - pet.w - 80, area.height() - pet.height() - 40)
    pet.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

