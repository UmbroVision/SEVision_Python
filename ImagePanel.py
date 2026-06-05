import wx
import cv2
import math
from ImageDropTarget import ImageDropTarget
import GlobalDef

class ImagePanel(wx.ScrolledWindow):
    def __init__(self, parent):
        super().__init__(parent, style=wx.BG_STYLE_PAINT | wx.HSCROLL | wx.VSCROLL)
        self.SetBackgroundStyle(wx.BG_STYLE_PAINT)
        self.SetDoubleBuffered(True)

        self.image = None
        self.cv_loadImage = None
        self.cv_image = None
        self.zoom = 1.0
        self.draw_mode = "None"
        self.is_drawing = False
        self.start_pt = wx.Point(0, 0)
        self.curr_pt = wx.Point(0, 0)
        self.drawn_rects = []

        self.SetDropTarget(ImageDropTarget(self))
        self.SetScrollRate(10, 10)

        # [추가] OS 수준의 더블 버퍼링 활성화
        self.SetDoubleBuffered(True)

        # 이벤트 바인딩
        self.Bind(wx.EVT_PAINT, self.on_paint)
        self.Bind(wx.EVT_SIZE, self.on_size)
        self.Bind(wx.EVT_MOUSEWHEEL, self.on_mouse_wheel)
        self.Bind(wx.EVT_SCROLLWIN, self.on_scroll)
        self.Bind(wx.EVT_LEFT_DOWN, self.on_left_down)
        self.Bind(wx.EVT_LEFT_UP, self.on_left_up)
        self.Bind(wx.EVT_MOTION, self.on_mouse_move)

    def load_image(self, path):
        self.cv_loadImage = cv2.imread(path)
        if self.cv_loadImage is not None:
            self.set_cv_image(self.cv_loadImage)
            return True
        else:
            wx.MessageBox(f"이미지를 불러올 수 없습니다: {path}", "Error", wx.OK | wx.ICON_ERROR)
            return False

    def set_cv_image(self, cv_img):
        self.cv_image = cv_img.copy()
        h, w = cv_img.shape[:2]
        rgb = cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB)
        self.image = wx.Image(w, h, rgb.tobytes())
        self.update_panel()

    def on_scroll(self, event):
        self.Refresh(False)
        event.Skip()

    def on_size(self, event):
        self.update_panel()
        event.Skip()

    def update_panel(self):
        if not self.image: return
        fw = int(self.image.GetWidth() * self.zoom)
        fh = int(self.image.GetHeight() * self.zoom)

        # 가상 사이즈 업데이트
        self.SetVirtualSize(fw, fh)

        # [수정] 즉시 갱신을 강제하여 줌 도중의 떨림 방지
        self.Refresh(False)
        self.Update()

    def get_view_params(self):
        """현재 화면에 보여야 할 원본 이미지의 ROI 범위를 계산합니다."""
        if not self.image: return None

        cw, ch = self.GetClientSize()
        if cw <= 0 or ch <= 0: return None

        sx, sy = self.GetViewStart()
        ux, uy = self.GetScrollPixelsPerUnit()

        # 현재 화면이 가리키는 원본 좌표 계산
        src_x = int((sx * ux) / self.zoom)
        src_y = int((sy * uy) / self.zoom)
        src_w = int(cw / self.zoom)
        src_h = int(ch / self.zoom)

        # 이미지 경계 제한
        src_x = max(0, min(src_x, self.image.GetWidth() - 1))
        src_y = max(0, min(src_y, self.image.GetHeight() - 1))
        src_w = max(1, min(src_w, self.image.GetWidth() - src_x))
        src_h = max(1, min(src_h, self.image.GetHeight() - src_y))

        return src_x, src_y, src_w, src_h, cw, ch

    def on_paint(self, event):
        dc = wx.AutoBufferedPaintDC(self)
        dc.SetBackground(wx.BLACK_BRUSH)
        dc.Clear()

        if not self.image: return

        # 가시 영역 정보 계산
        cw, ch = self.GetClientSize()
        if cw <= 0 or ch <= 0: return

        sx, sy = self.GetViewStart()
        ux, uy = self.GetScrollPixelsPerUnit()

        # 현재 스크롤 위치에 따른 원본 이미지의 ROI 계산
        src_x = int((sx * ux) / self.zoom)
        src_y = int((sy * uy) / self.zoom)
        src_w = int(cw / self.zoom)
        src_h = int(ch / self.zoom)

        # 1. 배경 출력 (고배율 격자 혹은 일반 이미지)
        if self.zoom >= 40.0:
            self.draw_pixel_grid(dc, src_x, src_y, src_w, src_h, cw, ch)
        else:
            img_w, img_h = self.image.GetSize()
            # 경계 제한 처리
            crop_x = max(0, min(src_x, img_w - 1))
            crop_y = max(0, min(src_y, img_h - 1))
            crop_w = max(1, min(src_w, img_w - crop_x))
            crop_h = max(1, min(src_h, img_h - crop_y))

            sub_img = self.image.GetSubImage(wx.Rect(crop_x, crop_y, crop_w, crop_h))
            scaled_bmp = wx.Bitmap(sub_img.Scale(cw, ch, wx.IMAGE_QUALITY_NORMAL))
            dc.DrawBitmap(scaled_bmp, 0, 0)

        # 2. [수정] 모든 모드에서 도형을 그릴 수 있도록 밖으로 배치
        self.draw_shapes(dc)

        # 3. 드로잉 중인 가이드 라인 (이미지 좌표 -> 화면 좌표 변환)
        if self.is_drawing and self.draw_mode == "Rect":
            dc.SetPen(wx.Pen(wx.GREEN, 1, wx.PENSTYLE_DOT))
            p1 = self.image_to_client(self.start_pt_img)
            dc.DrawRectangle(wx.Rect(p1, self.curr_pt))

    def draw_shapes(self, dc):
        dc.SetPen(wx.Pen(wx.GREEN, 2))
        dc.SetBrush(wx.TRANSPARENT_BRUSH)
        for r_img in self.drawn_rects:
            # 원본 좌표를 현재 화면 좌표로 변환하여 출력
            p1 = self.image_to_client(r_img.GetTopLeft())
            p2 = self.image_to_client(r_img.GetBottomRight())
            dc.DrawRectangle(wx.Rect(p1, p2))

    def draw_pixel_grid(self, dc, src_x, src_y, src_w, src_h, cw, ch):
        img_w, img_h = self.image.GetSize()
        pw = self.zoom
        ph = self.zoom

        font_size = max(6, int(pw / 4))
        dc.SetFont(wx.Font(font_size, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL))
        dc.SetPen(wx.TRANSPARENT_PEN)  # 테두리 제거

        sx, sy = self.GetViewStart()
        ux, uy = self.GetScrollPixelsPerUnit()

        for y in range(src_y, src_y + src_h + 1):
            if y >= img_h: break
            screen_y = int((y * self.zoom) - (sy * uy))

            for x in range(src_x, src_x + src_w + 1):
                if x >= img_w: break
                screen_x = int((x * self.zoom) - (sx * ux))

                r = self.image.GetRed(x, y)
                g = self.image.GetGreen(x, y)
                b = self.image.GetBlue(x, y)
                avg = (r + g + b) // 3

                dc.SetBrush(wx.Brush(wx.Colour(r, g, b)))
                dc.DrawRectangle(screen_x, screen_y, int(pw) + 1, int(ph) + 1)

                dc.SetTextForeground(wx.BLACK if avg > 128 else wx.WHITE)
                val_str = str(avg)
                tw, th = dc.GetTextExtent(val_str)
                if pw > tw and ph > th:
                    dc.DrawText(val_str, screen_x + (int(pw) - tw) // 2, screen_y + (int(ph) - th) // 2)

    def on_mouse_wheel(self, event):
        if event.ControlDown():
            if not self.image: return

            mouse_pos = event.GetPosition()

            # 1. 현재 마우스 좌표가 가리키는 원본 이미지 픽셀 위치 고정
            img_pt = self.client_to_image(mouse_pos)

            # 2. 배율 변경
            old_zoom = self.zoom
            if event.GetWheelRotation() > 0:
                self.zoom = min(self.zoom * 1.1, 100.0)
            else:
                self.zoom = max(self.zoom / 1.1, 0.01)

            if old_zoom != self.zoom:
                # 3. 가상 사이즈를 먼저 갱신해야 Scroll 범위가 확보됩니다.
                fw = int(self.image.GetWidth() * self.zoom)
                fh = int(self.image.GetHeight() * self.zoom)
                self.SetVirtualSize(fw, fh)

                # 4. 새 배율 기준 스크롤 위치 역산
                ux, uy = self.GetScrollPixelsPerUnit()
                new_sx = (img_pt.x * self.zoom - mouse_pos.x) / ux
                new_sy = (img_pt.y * self.zoom - mouse_pos.y) / uy

                # 5. 스크롤 후 즉시 갱신
                self.Scroll(int(new_sx), int(new_sy))
                self.Refresh(False)
                self.Update()
        else:
            event.Skip()

    def client_to_image(self, pt):
        sx, sy = self.GetViewStart()
        ux, uy = self.GetScrollPixelsPerUnit()
        img_x = (sx * ux + pt.x) / self.zoom
        img_y = (sy * uy + pt.y) / self.zoom
        return wx.Point(int(img_x), int(img_y))

    def image_to_client(self, pt):
        sx, sy = self.GetViewStart()
        ux, uy = self.GetScrollPixelsPerUnit()
        client_x = pt.x * self.zoom - (sx * ux)
        client_y = pt.y * self.zoom - (sy * uy)
        return wx.Point(int(client_x), int(client_y))

    def on_left_down(self, event):
        if self.draw_mode != "None":
            self.is_drawing = True
            # 클릭한 시점의 화면 좌표를 이미지 좌표로 즉시 변환하여 저장
            self.start_pt_img = self.client_to_image(event.GetPosition())
            self.curr_pt = event.GetPosition()

    def on_mouse_move(self, event):
        if self.is_drawing:
            self.curr_pt = event.GetPosition()
            self.Refresh(False)

    def on_left_up(self, event):
        if self.is_drawing:
            end_pt_img = self.client_to_image(event.GetPosition())
            # 이미지 절대 좌표 기준의 Rect를 저장
            rect_img = wx.Rect(self.start_pt_img, end_pt_img)
            self.drawn_rects.append(rect_img)
            self.is_drawing = False
            self.Refresh(False)