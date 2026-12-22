"""Holy Rosary desktop app (PySide6). Add a language: add an entry to i18n.json
and a button in LANGS below."""
import json, os, math, random, re, sys, datetime
from pathlib import Path
try:
    from PySide6.QtCore import Qt, QPointF, QRectF, QTimer
    from PySide6.QtGui import QColor, QFont, QBrush, QIcon, QLinearGradient, QPainter, QPen, QPixmap, QFontMetrics
    from PySide6.QtWidgets import (QApplication, QFrame, QMessageBox, QHBoxLayout, QLabel, QPushButton,
                                   QVBoxLayout, QWidget, QStackedLayout, QSizePolicy, QDialog, QScrollArea)
except ImportError:  # Ubuntu without PySide6: use PyQt5 from apt
    from PyQt5.QtCore import Qt, QPointF, QRectF, QTimer
    from PyQt5.QtGui import QColor, QFont, QBrush, QIcon, QLinearGradient, QPainter, QPen, QPixmap, QFontMetrics
    from PyQt5.QtWidgets import (QApplication, QFrame, QMessageBox, QHBoxLayout, QLabel, QPushButton,
                                 QVBoxLayout, QWidget, QStackedLayout, QSizePolicy, QDialog, QScrollArea)

I18N = json.loads((Path(__file__).parent / "i18n.json").read_text(encoding="utf-8"))
LANGS = [("en", "English"), ("ar", "العربية")]
# Sunday=0 ... Saturday=6
BY_DAY = ["glorious", "joyful", "sorrowful", "glorious", "luminous", "sorrowful", "joyful"]
GOLD = "#e8c987"
# Arabic-only mystery announcement steps, each on its own blue bead before the Our Father: (mystery set, mystery index) -> i18n key
MYST_STEPS = {("glorious", 0): "glo1", ("glorious", 1): "glo2", ("glorious", 2): "glo3", ("glorious", 3): "glo4", ("glorious", 4): "glo5", ("joyful", 0): "mys1", ("joyful", 1): "mys2", ("joyful", 2): "mys3", ("joyful", 3): "mys4", ("joyful", 4): "mys5",
              ("luminous", 0): "lum1", ("luminous", 1): "lum2", ("luminous", 2): "lum3", ("luminous", 3): "lum4", ("luminous", 4): "lum5",
              ("sorrowful", 0): "sor1", ("sorrowful", 1): "sor2", ("sorrowful", 2): "sor3", ("sorrowful", 3): "sor4", ("sorrowful", 4): "sor5"}
# mystery popups that show a picture above the text: i18n key -> image file next to this one
MYST_IMG = {"glo1": "resurrection.jpg", "glo2": "ascension.jpg", "mys1": "annunciation.jpg", "mys2": "visitation.jpg", "mys3": "nativity.jpg", "mys4": "presentation.jpg", "mys5": "finding.jpg",
            "lum1": "baptism.jpg", "lum2": "cana.jpg", "lum3": "kingdom.jpg", "lum4": "transfiguration.jpg",
            "lum5": "eucharist.jpg", "sor1": "agony.jpg", "sor2": "scourging.jpg",
            "sor3": "crowning.jpg", "sor4": "carrying.jpg", "sor5": "crucifixion.jpg", "glo3": "pentecost.jpg", "glo4": "assumption.jpg", "glo5": "coronation.jpg"}
# landscape paintings that fill the popup width instead of the small 440x266 picture box
MYST_IMG_WIDE = {"sor2", "sor3"}
# portrait paintings: the popup is taller and the picture takes the height instead of the width
MYST_IMG_TALL = {"glo3", "glo4", "glo5"}
# courtesy credit drawn small under the painting (public-domain photographs, credit not required)
MYST_CREDIT = {"glo5": "Raphael, Pinacoteca Vaticana"}
# Scripture citations are drawn exactly as they are stored. Nothing is injected into the Arabic
# text at display time: forcing a verse range into a left-to-right island ("26-27") makes an Arabic
# reader, who reads the line from the right, meet 27 before 26, so the range reads backwards on
# screen (his report on 3.50, 22 Dec 2026). Left to bidi, a range comes out with the smaller number
# on the right, which is the order the range is read in. Checked on every Arabic page, pixel by
# pixel, in 3.51.
def display_text(text, key, lang="ar"):
    """What the popup draws for this page. The stored text is never modified."""
    return text


def step_sig(step):
    """What identifies the prayer a step says, independent of the language it is said in:
    the prayer, the decade, and the bead count (the wording and the headings differ per language)."""
    return (step.get("k"), step.get("dec"), step.get("bead"))


def same_step_index(steps, sig, fallback):
    """Index in `steps` of the step with this signature; if that prayer does not exist in this
    language (the English chaplet has two prayers Arabic does not), the nearest step on the same bead."""
    for i, st in enumerate(steps):
        if step_sig(st) == sig: return i
    want = fallback if 0 <= fallback < len(steps) else 0
    if not steps: return 0
    pos = steps[want].get("pos")
    near = [i for i, st in enumerate(steps) if st.get("pos") == pos]
    return min(near, key=lambda i: abs(i - fallback)) if near else want


# saved settings (language, saved prayer place) live in ~/.config/rosary-app/state.json
STATE_FILE = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "rosary-app" / "state.json"
def load_state():
    try: return json.loads(STATE_FILE.read_text("utf-8"))
    except Exception: return {}
def save_state(**kw):
    st = load_state(); st.update(kw)
    for k in [k for k, v in st.items() if v is None]: del st[k]
    try: STATE_FILE.parent.mkdir(parents=True, exist_ok=True); STATE_FILE.write_text(json.dumps(st), "utf-8")
    except Exception: pass

QSS = f"""
QLabel {{ color:#eaf0ff; background:transparent; }}
#card {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 rgba(12,26,90,170), stop:1 rgba(8,18,70,150));
         border:1px solid rgba(255,255,255,60); border-radius:22px; }}
QPushButton {{ color:#eaf0ff; background:rgba(255,255,255,22); border:1px solid rgba(255,255,255,70);
              border-radius:20px; padding:10px 26px; font-size:15px; }}
QPushButton:hover {{ background:rgba(255,255,255,45); }}
QPushButton[gold="true"] {{ color:#1a1a2e; font-weight:600; border:1px solid transparent; border-radius:20px;
   background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 {GOLD}, stop:1 #b8924a); }}
QPushButton[tab="true"] {{ border-radius:14px; padding:14px 6px; }}
QPushButton[tab="true"][on="true"] {{ border:1px solid {GOLD}; background:rgba(232,201,135,50); }}
QPushButton[lang="true"] {{ padding:6px 16px; border:1px solid transparent; border-radius:15px; background:transparent; color:#9fb0d8; }}
QPushButton[lang="true"][on="true"] {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 {GOLD}, stop:1 #b8924a); color:#1a1a2e; font-weight:600; }}
QPushButton[small="true"] {{ padding:6px 14px; border-radius:14px; font-size:13px; }}
"""


class FitLabel(QLabel):
    """A word-wrapped label that shrinks its own type until the whole prayer fits the box it is
    given, and never grows past the size the step asked for. Drawing is done here instead of
    letting QLabel clip, so a long prayer stays readable in a small window (3.50)."""
    MIN_PX = 10

    def __init__(self, text, size=19, color="#f3f6ff", align=None):
        super().__init__("")
        self._text = text; self._max = size; self._px = size
        self._color = QColor(color); self._align = (align if align is not None else Qt.AlignCenter) | Qt.TextWordWrap
        self.setTextFormat(Qt.PlainText)
        self.setMinimumHeight(90)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    def text(self):
        return self._text

    def fits(self, px, w, h):
        f = QFont(self.font()); f.setPixelSize(px)
        need = QFontMetrics(f).boundingRect(0, 0, max(1, w), 10000, self._align, self._text).height()
        return need <= h

    def resizeEvent(self, e):
        super().resizeEvent(e); self.update()

    def paintEvent(self, _):
        w, h = self.width(), self.height()
        px = self._max
        if not self.fits(px, w, h):
            lo, hi = self.MIN_PX, self._max
            if not self.fits(lo, w, h): px = lo
            else:
                while lo < hi:                      # largest size that still fits
                    mid = (lo + hi + 1) // 2
                    if self.fits(mid, w, h): lo = mid
                    else: hi = mid - 1
                px = lo
        self._px = px
        f = QFont(self.font()); f.setPixelSize(px)
        p = QPainter(self); p.setFont(f); p.setPen(self._color)
        p.drawText(self.rect(), self._align, self._text)
        p.end()


class Background(QWidget):
    """Blue gradient with the Virgin Mary picture centered behind everything
    at 60% opacity (edges feathered into the blue)."""
    OPACITY = 0.60

    def __init__(self):
        super().__init__()
        self.pix = QPixmap(str(Path(__file__).parent / "mary.png"))
        self.pix_mercy = QPixmap(str(Path(__file__).parent / "mercy.png"))
        self.mercy = False
    def use_mercy(self, on):
        if on != self.mercy: self.mercy = on; self.update()

    def paintEvent(self, _):
        p = QPainter(self); p.setRenderHint(QPainter.SmoothPixmapTransform)
        w, h = self.width(), self.height()
        g = QLinearGradient(0, 0, w * .6, h)
        g.setColorAt(0, QColor("#0a1a60")); g.setColorAt(.55, QColor("#0c2a8a")); g.setColorAt(1, QColor("#081a5c"))
        p.fillRect(self.rect(), g)
        pix = self.pix_mercy if self.mercy and not self.pix_mercy.isNull() else self.pix
        if not pix.isNull():
            th = h; tw = int(pix.width() * th / pix.height())
            p.setOpacity(self.OPACITY)
            p.drawPixmap((w - tw) // 2, 0, tw, th, pix)
            p.setOpacity(1.0)
        p.end()


class Beads(QWidget):
    """Heart rosary. pos 0 = cross, 1 = big bead, 2-4 = three small, 5 = big bead at the heart top,
    then 54 ring slots clockwise from the top (pos 6..59); big beads close each decade."""
    def __init__(self, pos=0, wrap=False, on_bead=None):
        super().__init__(); self.pos = pos; self.wrap = wrap; self.on_bead = on_bead
        self.brushes = {'gold': QBrush(QColor(GOLD)), 'blue': QBrush(QColor(70, 130, 255, 235)), 'dim': QBrush(QColor(255, 255, 255, 90)), 'hi1': QBrush(QColor(255, 255, 255, 200)), 'hi2': QBrush(QColor(255, 255, 255, 110))}
        self.setMinimumHeight(220); self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        if on_bead is not None: self.setCursor(Qt.PointingHandCursor)
        n = 4000; pts = []
        for i in range(n + 1):
            t = 2 * math.pi * i / n   # t=0 is the cusp at the top, going right (clockwise on screen)
            x = 16 * math.sin(t) ** 3
            y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
            y = -y
            if y > 11: y = 11 + (y - 11) * 0.4      # round off the bottom tip
            pts.append((x, y))
        d = [0.0]
        for i in range(1, len(pts)):
            d.append(d[-1] + math.hypot(pts[i][0] - pts[i-1][0], pts[i][1] - pts[i-1][1]))
        self.slots = []
        for k in range(55):
            target = d[-1] * k / 55; j = 0
            while d[j] < target: j += 1
            x, y = pts[j]
            if k in (27, 28): x = math.copysign(0.5, x if x else (k - 27.5))   # two bottom beads close together
            self.slots.append((x, y))

    def bead_spots(self):
        """Clickable bead centres and radii in widget coordinates, keyed by prayer position."""
        sc = max(5.0, min(18.0, (self.height() - 30) / 26.4, (self.width() - 50) / 33.0))
        cx = self.width() / 2; cy = self.height() - 12 - 13.4 * sc   # heart sits at the bottom, close to the text
        cuspy = cy + self.slots[0][1] * sc
        sp = 2.3 * sc
        spots = {}
        for k in range(1, 55):
            big = k % 11 == 0 and k <= 44
            hx, hy = self.slots[k]
            spots[5 + k] = (cx + hx * sc, cy + hy * sc, max(4.2, (0.7 if big else 0.4) * sc), big)
        for i, idx in enumerate((5, 4, 3, 2, 1)):
            big = idx in (5, 1)
            spots[idx] = (cx, cuspy + i * sp, max(4.6, (0.66 if big else 0.46) * sc), big)
        return spots, sc, cuspy, sp

    def paintEvent(self, _):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        spots, sc, cuspy, sp = self.bead_spots()
        cx = self.width() / 2
        B = self.brushes
        def bead(idx):
            x, y, r, big = spots[idx]
            on = self.wrap or idx <= self.pos
            p.setPen(Qt.NoPen)
            p.setBrush(B['gold'] if on else (B['blue'] if big else B['dim']))
            p.drawEllipse(QPointF(x, y), r, r)
            if big:
                p.setBrush(B['hi1'] if on else B['hi2']); p.drawEllipse(QPointF(x - r * .3, y - r * .3), r * .3, r * .3)
            if idx == self.pos and not self.wrap:
                p.setBrush(QBrush()); p.setPen(QPen(QColor("#ffffff"), 2.2)); p.drawEllipse(QPointF(x, y), r + 4, r + 4)
        # ring: slots 1..54; slot 55k-style: big at 11, 22, 33, 44; slot 0 is the big bead at the top
        for k in range(1, 55): bead(5 + k)
        # tail: pos 5 (big, at the cusp), 4,3,2 small, 1 big, then the cross
        for idx in (5, 4, 3, 2, 1): bead(idx)
        on = self.wrap or self.pos >= 0
        ch = 4.6 * sc; cw = ch * 0.62; ctop = cuspy + 4 * sp + sp * 0.55
        p.setPen(Qt.NoPen); p.setBrush(QColor(GOLD))
        t = max(6.0, sc * 0.7)
        p.drawRoundedRect(QRectF(cx - t / 2, ctop, t, ch), 2, 2)
        p.drawRoundedRect(QRectF(cx - cw / 2, ctop + ch * 0.22, cw, t), 2, 2)
        if self.pos == 0 and not self.wrap:
            p.setBrush(QBrush()); p.setPen(QPen(QColor("#ffffff"), 2.2)); p.drawRoundedRect(QRectF(cx - cw / 2 - 5, ctop - 5, cw + 10, ch + 10), 6, 6)
        p.end()

    def mouseReleaseEvent(self, e):
        if self.on_bead is None or e.button() != Qt.LeftButton:
            return super().mouseReleaseEvent(e)
        q = e.position() if hasattr(e, "position") else e.pos()
        x0, y0 = float(q.x()), float(q.y())
        best = None
        for idx, (x, y, r, _big) in self.bead_spots()[0].items():
            dist = math.hypot(x0 - x, y0 - y)
            if dist <= max(14.0, r + 8.0) and (best is None or dist < best[0]): best = (dist, idx)
        if best is not None:
            e.accept(); self.on_bead(best[1])
        else:
            super().mouseReleaseEvent(e)


def build(kind, lang="en"):
    s = []
    def S(k, txt, pos, **e): s.append(dict(k=k, txt=txt, pos=pos, **e))
    if kind == "mercy":
        # English only: the opening prayer from prayrosary.net/chaplets/divine-mercy, said on the crucifix
        # before the sign of the cross (he asked for it; the Arabic chaplet keeps nothing at the cross).
        if lang != "ar": S("mercyOpening", "mercyOpening", 0)
        # Divine Mercy order exactly as he gave it (Signal 1797896348360, 22 Dec 2026): nothing at the cross;
        # the chaplet starts on the blue bead after it with the sign of the cross, then Our Father, one
        # Hail Mary and the Creed on the three small beads; the Eternal Father prayer opens every decade
        # and ten Sorrowful Passion beads follow it; the loop ends back on the second bead, which takes
        # Holy God three times, then the Blood and Water prayer and the closing sign of the cross.
        S("sign", "signShort", 1)
        S("our", "our", 2)
        S("hail", "hail", 3)
        S("creed", "creed", 4)
        for d in range(5):
            ep = 5 if d == 0 else 5 + 11 * d
            S("eternal", "eternal", ep, dec=d + 1)
            for b in range(1, 11): S("passion", "passion", 5 + d * 11 + b, dec=d + 1, bead=b, of=10)
        for b in range(1, 4): S("holyGod", "holyGod", 3, wrap=True, bead=b, of=3)
        S("blood", "blood", 3, wrap=True)
        # English only: the page's optional closing prayer, before the closing sign of the cross.
        if lang != "ar": S("mercyClose", "mercyClose", 3, wrap=True)
        S("sign", "signEndMercy", 3, wrap=True)
        return s
    S("sign", "sign", 0)
    S("creed", "creed", 1)
    S("hs", "hs", 1)   # Holy Spirit prayer button on the same Creed bead
    S("contrition", "contrition", 1); S("offering", "offering", 1)   # same bead, shown as direct text
    S("our", "our", 1)   # same Creed bead: the Our Father after the offering prayer and before the first Hail Mary (his request, Telegram 61787533)
    for b in range(3): S("hail", "hail", 2 + b, bead=b + 1, of=3)
    S("glory", "glory", 5)
    # second blue bead: the first mystery's page, then the Our Father, before the Hail Marys
    key = MYST_STEPS.get((kind, 0))
    if key: S(key, key, 5)
    S("our", "our", 5)
    for d in range(5):
        for b in range(1, 11): S("hail", "hail", 5 + d * 11 + b, dec=d + 1, mys=d, bead=b, of=10)
        ep = 5 + d * 11 + 11 if d < 4 else 5; w = d == 4
        S("glory", "glory", ep, dec=d + 1, mys=d, wrap=w); S("fatima", "fatima", ep, dec=d + 1, mys=d, wrap=w)
        key = MYST_STEPS.get((kind, d + 1))   # the next mystery's page on the next blue bead, before the Our Father
        if key: S(key, key, ep, wrap=w)
        if d < 4:   # the last bead has no Our Father here: the Fatima prayer leads straight into the closing prayers,
                    # which say the Our Father later, after the Litany and the Pope's intentions (his request, Telegram 52496808)
            S("our", "our", ep, dec=d + 1, mys=d, wrap=w)
    # Closing prayers on the last blue bead, straight after the Fatima prayer (his spec, Telegram 52473121):
    # Hail Holy Queen and the Litany of Loreto as popup buttons, then Sub Tuum, Pray for us,
    # the Pope's intentions, Our Father, Hail Mary, Glory Be and the sign of the cross. Rosary only, not Divine Mercy.
    S("salve", "salveQ", 5, wrap=True)
    S("litany", "litany", 5, wrap=True)
    S("subtuum", "subtuum", 5, wrap=True)
    # English only: the Hail Holy Queen he took from prayrosary.net already ends with "Pray for us, O Holy
    # Mother of God...", so the separate versicle step would say it twice; Arabic keeps its own step.
    if lang == "ar": S("prayforus", "prayforus", 5, wrap=True)
    S("pope", "pope", 5, wrap=True)
    S("our", "our", 5, wrap=True)
    S("hail", "hail", 5, wrap=True)
    S("glory", "glory", 5, wrap=True)
    # English only: the closing prayer from prayrosary.net/pray (O God, whose only begotten Son...).
    # Arabic keeps its own closing as it is; he asked for this on the English side only.
    if lang != "ar": S("final", "finalPrayer", 5, wrap=True)
    S("sign", "signEnd", 5, wrap=True)
    return s


class Window(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Holy Rosary"); self.resize(1100, 1000); self.setMinimumSize(700, 640)
        st = load_state(); self.lang = st.get("lang") if st.get("lang") in I18N else "en"; self.set = BY_DAY[(datetime.date.today().isoweekday() % 7)]
        self.steps = []; self.i = 0; self.mode = "home"
        self.undo_from = None; self.undo_target = None; self.undo_token = 0
        self.setStyleSheet(QSS)
        root = QStackedLayout(self); root.setStackingMode(QStackedLayout.StackAll)
        self.bg = Background(); root.addWidget(self.bg)
        page = QWidget(); root.addWidget(page); root.setCurrentWidget(page)
        self.outer = QVBoxLayout(page); self.outer.setContentsMargins(40, 24, 40, 24)
        top = QHBoxLayout(); self.title = QLabel(); self.title.setStyleSheet(f"color:{GOLD}; font-size:18px; letter-spacing:1px;")
        pill = QFrame(); pill.setStyleSheet("QFrame{background:rgba(255,255,255,22);border:1px solid rgba(255,255,255,40);border-radius:18px;}")
        pl = QHBoxLayout(pill); pl.setContentsMargins(3, 3, 3, 3); pl.setSpacing(0); self.langbtns = {}
        for code, name in LANGS:
            b = QPushButton(name); b.setProperty("lang", True); b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _=False, c=code: self.set_lang(c)); pl.addWidget(b); self.langbtns[code] = b
        sp = QWidget(); sp.setFixedWidth(pill.sizeHint().width())
        top.addWidget(sp); top.addStretch(); top.addWidget(self.title); top.addStretch(); top.addWidget(pill)
        self.outer.addLayout(top)
        self.card = QFrame(); self.card.setObjectName("card")
        self.cl = QVBoxLayout(self.card); self.cl.setContentsMargins(28, 24, 28, 24); self.cl.setSpacing(10)
        self.outer.addWidget(self.card, 1)
        self.refresh()

    def resizeEvent(self, e):
        # content card is centered on top of the picture
        side = max(30, (self.width() - 720) // 2)
        self.outer.setContentsMargins(side, 24, side, 24)
        super().resizeEvent(e)

    # helpers
    def T(self): return I18N[self.lang]
    def clear(self):
        def wipe(layout):
            while layout.count():
                it = layout.takeAt(0)
                w = it.widget()
                if w is not None:
                    w.hide(); w.deleteLater()
                elif it.layout() is not None:
                    wipe(it.layout())
        wipe(self.cl)
    def label(self, text, size=15, color=None, align=None, wrap=True):
        l = QLabel(text); l.setWordWrap(wrap); l.setTextFormat(Qt.PlainText)
        l.setStyleSheet(f"font-size:{size}px;" + (f"color:{color};" if color else ""))
        if align: l.setAlignment(align)
        return l
    def btn(self, text, fn, gold=False):
        b = QPushButton(text); b.clicked.connect(fn); b.setCursor(Qt.PointingHandCursor)
        if gold: b.setProperty("gold", True)
        return b

    def set_lang(self, c):
        # Switching language in the middle of a prayer keeps the same prayer on screen: the two
        # step lists are not the same length (Arabic has the "pray for us" versicle, English has the
        # final prayer, and the English chaplet has its opening and closing prayers), so carrying the
        # step number over would silently move the person to a different prayer (3.50).
        sig = step_sig(self.steps[self.i]) if (self.mode == "pray" and 0 <= self.i < len(self.steps)) else None
        old_i = self.i
        self.clear_undo(); self.lang = c; save_state(lang=c)
        if sig is not None:
            self.i = same_step_index(build(self.set, c), sig, old_i)
        self.refresh()
    def refresh(self):
        t = self.T()
        self.setLayoutDirection(Qt.RightToLeft if t["dir"] == "rtl" else Qt.LeftToRight)
        self.setFont(QFont("Noto Kufi Arabic" if self.lang == "ar" else "Noto Sans", 11))
        self.title.setText(f'{t["app"]} · {t["sets"][self.set]}')
        for c, b in self.langbtns.items():
            b.setProperty("on", c == self.lang); b.style().unpolish(b); b.style().polish(b)
        self.pray_rebuild() if self.mode == "pray" else self.home()

    def pray_rebuild(self):
        # step lists depend on the language (Arabic has an extra Holy Spirit step), so rebuild on a language switch
        self.steps = build(self.set, self.lang)
        self.pray()

    def home(self):
        self.clear_undo(); self.mode = "home"; t = self.T(); self.clear(); self.bg.use_mercy(False)
        today = BY_DAY[datetime.date.today().isoweekday() % 7]
        dn = t["days"][datetime.date.today().isoweekday() % 7]
        self.cl.addWidget(self.label(f"{dn} · {t['intro']}", 13, "#9fb0d8"))
        self.cl.addWidget(self.label(t["sets"][self.set], 28))
        row = QHBoxLayout(); row.setSpacing(10)
        for k in ("joyful", "luminous", "sorrowful", "glorious"):
            b = QPushButton(t["sets"][k] + (f"\n{t['today']}" if k == today else ""))
            b.setProperty("tab", True); b.setProperty("on", k == self.set); b.setCursor(Qt.PointingHandCursor)
            b.setFixedHeight(66)   # the "today" marker adds a second line: keep the four tabs level
            b.clicked.connect(lambda _=False, k=k: self.pick(k)); row.addWidget(b)
        self.cl.addLayout(row)
        if self.set != "mercy":
            for n, m in enumerate(t["mysteries"][self.set], 1):
                r = QHBoxLayout(); num = self.label(str(n), 15, GOLD, wrap=False); num.setFixedWidth(28)
                r.addWidget(num); r.addWidget(self.label(m, 16), 1)   # stretch: the name gets the row, so it only wraps when it has to
                w = QWidget(); w.setLayout(r); w.setStyleSheet("border-bottom:1px solid rgba(255,255,255,20);"); self.cl.addWidget(w)
        row = QHBoxLayout()
        row.addWidget(self.btn(t["begin"], lambda: self.start(self.set), True))
        row.addWidget(self.btn(t["sets"]["mercy"], lambda: self.start("mercy"))); row.addStretch()
        sv = self.saved_progress()
        if sv:
            self.cl.addWidget(self.label(f"{t['resumeAt']}{t['sets'][sv[0]]}", 13, "#9fb0d8"))
            self.cl.addWidget(self.btn(t["resume"], lambda: self.resume(sv), True), 0, Qt.AlignLeft)
        self.cl.addLayout(row); self.cl.addStretch(1)
    def saved_progress(self):
        p = load_state().get("progress")
        try:
            k, i = p["set"], int(p["i"])
            if k not in I18N[self.lang]["sets"]: return None
            steps = build(k, self.lang)
            # Saved in the other language: the same step number is a different prayer there (the two
            # step lists differ by a step or two), so the place is worked out from the language the
            # prayer was saved in, not carried over as a number (3.50).
            other = p.get("lang")
            if other in I18N and other != self.lang:
                old = build(k, other)
                if 0 <= i < len(old):
                    return k, same_step_index(steps, step_sig(old[i]), min(i, len(steps) - 1))
            if 0 <= i < len(steps): return k, i
        except Exception: pass
        return None
    def resume(self, sv):
        self.start(sv[0]); self.i = sv[1]; self.pray()
    def closeEvent(self, e):
        if self.mode == "pray" and self.steps and self.i < len(self.steps):
            t = self.T(); m = QMessageBox(self); m.setWindowTitle(t["closeT"]); m.setText(t["closeQ"]); m.setIcon(QMessageBox.Question)
            m.setLayoutDirection(Qt.RightToLeft if t["dir"] == "rtl" else Qt.LeftToRight)
            m.setStyleSheet("QMessageBox{background:#0c1a5a;} QLabel{color:#eaf0ff;font-size:15px;min-width:340px;} QPushButton{color:#eaf0ff;background:rgba(255,255,255,25);border:1px solid rgba(255,255,255,80);border-radius:14px;padding:8px 18px;}")
            b_save = m.addButton(t["save"], QMessageBox.AcceptRole)
            b_no = m.addButton(t["nosave"], QMessageBox.DestructiveRole)
            b_c = m.addButton(t["cancel"], QMessageBox.RejectRole); m.setDefaultButton(b_save)
            (m.exec() if hasattr(m, "exec") else m.exec_())
            c = m.clickedButton()
            if c is b_save: save_state(progress={"set": self.set, "i": self.i, "lang": self.lang})
            elif c is b_no: save_state(progress=None)
            else: e.ignore(); return
        elif self.mode == "pray" and self.steps and self.i >= len(self.steps): save_state(progress=None)
        e.accept()
    def pick(self, k): self.set = k; self.refresh()
    def start(self, k):
        self.clear_undo(); save_state(progress=None); self.set = k; self.title.setText(f'{self.T()["app"]} · {self.T()["sets"][k]}'); self.steps = build(k, self.lang); self.i = 0; self.pray()

    def pray(self):
        self.mode = "pray"; t = self.T(); self.clear(); self.bg.use_mercy(self.set == "mercy")
        if self.i >= len(self.steps):
            save_state(progress=None)   # finished: an old saved place must not come back next launch
            self.cl.addWidget(self.label(t["done"], 28, align=Qt.AlignCenter))
            self.cl.addWidget(self.label(t["doneT"], 18, align=Qt.AlignCenter))
            self.cl.addWidget(self.btn(t["again"], self.home, True), 0, Qt.AlignCenter); return
        s = self.steps[self.i]
        bd = Beads(s["pos"], s.get("wrap", False), self.jump_to_bead); self.cl.addWidget(bd, 2)
        if "mys" in s and self.set != "mercy":
            self.cl.addWidget(self.label(f"{t['decade']} {s['dec']} · {t['mysteries'][self.set][s['mys']]}", 13, "#9fb0d8"))
        elif "dec" in s:
            self.cl.addWidget(self.label(f"{t['decade']} {s['dec']}", 13, "#9fb0d8"))
        self.cl.addWidget(self.label(t["k"][s["k"]], 24, align=Qt.AlignCenter))
        if t.get(s["txt"] + "Btn") and (s["txt"] in ("creed", "hs", "salveQ", "litany") or s["txt"] in MYST_STEPS.values()):
            # long prayer (Arabic): show a button that opens the full text in its own window
            key = s["txt"]
            box = QWidget(); box.setMinimumHeight(120); bl = QVBoxLayout(box); bl.setContentsMargins(0, 0, 0, 0)
            bl.addWidget(self.btn(t[key + "Btn"], lambda _=False, k=key: self.show_prayer(k), True), 0, Qt.AlignCenter)
            self.cl.addWidget(box)
            return self.pray_nav()
        body = t["t"][s["txt"]]; fs = (19 if self.lang == "en" else 21) if len(body) < 330 else (15 if self.lang == "en" else 17)
        if len(body) > 600 and self.lang == "en": fs = 13   # long English Creed: smaller font so the rosary keeps its size
        txt = FitLabel(body, fs, "#f3f6ff", Qt.AlignCenter)   # shrinks to fit instead of clipping
        self.cl.addWidget(txt, 1)
        if "bead" in s:
            c = self.label(f"{s['bead']} / {s['of']}", 14, "#9fb0d8", Qt.AlignCenter); c.setLayoutDirection(Qt.LeftToRight); self.cl.addWidget(c)
        self.pray_nav()
    def show_creed(self): self.show_prayer("creed")
    def show_prayer(self, key):
        t = self.T(); dlg = QDialog(self); dlg.setWindowTitle(t[key + "Btn"])
        pic = MYST_IMG.get(key)   # picture popups are wider and taller so the picture sits above the text
        long_txt = len(t["t"][key]) > 700   # long mystery text: taller popup so the whole text shows under the picture
        if not pic: w0, h0 = 620, 560
        elif key in MYST_IMG_TALL: w0, h0 = 720, 1040   # portrait painting: tall popup so the picture shows at a readable size
        elif key in MYST_IMG_WIDE: w0, h0 = 720, (980 if long_txt else 820)   # wide painting: a little taller so the text fits; long text gets a taller popup
        else: w0, h0 = 720, 740
        scr = self.screen().availableGeometry() if self.screen() else None
        if scr: w0 = min(w0, scr.width() - 60); h0 = min(h0, scr.height() - 80)
        dlg.resize(w0, h0)
        dlg.setLayoutDirection(Qt.RightToLeft if t["dir"] == "rtl" else Qt.LeftToRight)
        dlg.setStyleSheet("QDialog{background:#0c1a5a;} QLabel{color:#f3f6ff;font-size:20px;} QScrollArea{border:none;background:transparent;} QScrollBar:vertical{background:rgba(255,255,255,15);width:10px;border-radius:5px;} QScrollBar::handle:vertical{background:rgba(255,255,255,90);border-radius:5px;} QPushButton{color:#eaf0ff;background:rgba(255,255,255,25);border:1px solid rgba(255,255,255,80);border-radius:14px;padding:8px 22px;font-size:15px;}")
        lay = QVBoxLayout(dlg); lay.setContentsMargins(24, 20, 24, 20)
        head = QLabel(t[key + "Btn"]); head.setAlignment(Qt.AlignCenter); head.setStyleSheet(f"color:{GOLD};font-size:26px;"); lay.addWidget(head)
        if pic:   # picture above the text, kept small (he asked for it smaller, not full width)
            pm = QPixmap(str(Path(__file__).parent / pic))
            if not pm.isNull():
                img = QLabel(); img.setAlignment(Qt.AlignCenter)
                mw = min(440, w0 - 80); mh = max(150, min(266, int(h0 * 0.38)))
                if key in MYST_IMG_WIDE and pm.width() > pm.height():
                    mh = max(mh, int(mw * pm.height() / pm.width()))   # landscape: fill the popup width
                elif key in MYST_IMG_TALL:
                    # portrait: take the height, but never squeeze the prayer under the painting below
                    # a readable few lines (3.50)
                    mh = max(150, min(int(h0 * 0.55), h0 - 300))
                img.setPixmap(pm.scaled(mw, mh, Qt.KeepAspectRatio, Qt.SmoothTransformation))
                lay.addWidget(img, 0, Qt.AlignHCenter)
                credit = MYST_CREDIT.get(key)
                if credit:
                    cr = QLabel(credit); cr.setAlignment(Qt.AlignCenter)
                    cr.setStyleSheet("color:rgba(243,246,255,150);font-size:12px;")
                    lay.addWidget(cr, 0, Qt.AlignHCenter)
        shown = display_text(t["t"][key], key, self.lang)
        body = QLabel(shown); body.setWordWrap(True); body.setTextFormat(Qt.PlainText)
        body.setStyleSheet("font-size:17px;" if len(t["t"][key]) > 500 else "")
        body.setAlignment(Qt.AlignAbsolute | Qt.AlignRight | Qt.AlignTop) if t["dir"] == "rtl" else body.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        body.setContentsMargins(6, 6, 6, 6)
        sa = QScrollArea(); sa.setWidgetResizable(True); sa.setWidget(body); lay.addWidget(sa, 1)
        cb = QPushButton(t["creedClose"]); cb.setCursor(Qt.PointingHandCursor); cb.clicked.connect(dlg.accept); lay.addWidget(cb, 0, Qt.AlignCenter)
        self.creed_dlg = dlg
        (dlg.exec() if hasattr(dlg, "exec") else dlg.exec_())
    def pray_nav(self):
        t = self.T()
        if self.undo_from is not None:
            note = QHBoxLayout(); note.setSpacing(8)
            msg = self.label(t["jumpNotice"], 13, "#9fb0d8", wrap=False)
            undo = self.btn(t["undoJump"], self.undo_jump); undo.setProperty("small", True)
            note.addStretch(); note.addWidget(msg); note.addWidget(undo); note.addStretch()
            self.cl.addLayout(note)
            token = self.undo_token
            QTimer.singleShot(10000, lambda token=token: self.expire_undo(token))
        nav = QHBoxLayout()
        pb = self.btn(t["prev"], self.prev); pb.setEnabled(self.i > 0)   # nothing to go back to on the first step
        nav.addWidget(pb); nav.addStretch()
        nav.addWidget(self.btn(t["again"], self.home)); nav.addStretch()
        nav.addWidget(self.btn(t["reset"], self.confirm_reset)); nav.addStretch()
        nav.addWidget(self.btn(t["next"], self.next, True)); self.cl.addLayout(nav)
    def clear_undo(self):
        self.undo_from = None; self.undo_target = None; self.undo_token += 1
    def jump_to_bead(self, pos):
        if self.mode != "pray" or not self.steps or self.i >= len(self.steps): return
        if self.steps[self.i]["pos"] == pos: return   # already praying on this bead
        choices = [i for i, step in enumerate(self.steps) if step["pos"] == pos]
        if not choices: return
        target = min(choices, key=lambda i: (abs(i - self.i), i))   # a few physical beads are reused at the end
        self.undo_from = self.i; self.undo_target = target; self.undo_token += 1
        self.i = target; self.pray()
    def undo_jump(self):
        if self.undo_from is None: return
        self.i = self.undo_from; self.clear_undo(); self.pray()
    def expire_undo(self, token):
        if token != self.undo_token or self.undo_from is None: return
        target = self.undo_target; self.clear_undo()
        if self.mode == "pray" and self.i == target: self.pray()
    def confirm_reset(self):
        t = self.T(); m = QMessageBox(self); m.setWindowTitle(t["resetT"]); m.setText(t["resetQ"]); m.setIcon(QMessageBox.Question)
        m.setLayoutDirection(Qt.RightToLeft if t["dir"] == "rtl" else Qt.LeftToRight)
        m.setStyleSheet("QMessageBox{background:#0c1a5a;} QLabel{color:#eaf0ff;font-size:15px;min-width:340px;} QPushButton{color:#eaf0ff;background:rgba(255,255,255,25);border:1px solid rgba(255,255,255,80);border-radius:14px;padding:8px 18px;}")
        b_go = m.addButton(t["resetGo"], QMessageBox.DestructiveRole)
        b_c = m.addButton(t["resetCancel"], QMessageBox.RejectRole); m.setDefaultButton(b_c)
        (m.exec() if hasattr(m, "exec") else m.exec_())
        if m.clickedButton() is b_go:
            self.clear_undo(); self.i = 0; self.pray()
    def next(self): self.clear_undo(); self.i += 1; self.pray()
    def prev(self):
        self.clear_undo()
        if self.i > 0: self.i -= 1; self.pray()
    def keyPressEvent(self, e):
        if self.mode != "pray": return
        rtl = self.T()["dir"] == "rtl"
        if e.key() == Qt.Key_Space or e.key() == (Qt.Key_Left if rtl else Qt.Key_Right): self.next()
        elif e.key() == (Qt.Key_Right if rtl else Qt.Key_Left): self.prev()


def main():
    app = QApplication(sys.argv); app.setApplicationName("rosary-app")
    app.setDesktopFileName("rosary-app")   # matches rosary-app.desktop so the dock/taskbar shows the icon
    ic = QIcon.fromTheme("rosary-app")
    if ic.isNull():
        for f in ("/usr/share/icons/hicolor/256x256/apps/rosary-app.png", str(Path(__file__).with_name("icon.png"))):
            if Path(f).exists(): ic = QIcon(f); break
    app.setWindowIcon(ic)
    w = Window(); w.show(); sys.exit(app.exec() if hasattr(app, 'exec') else app.exec_())

if __name__ == "__main__":
    main()
