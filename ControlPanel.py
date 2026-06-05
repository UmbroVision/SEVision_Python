import wx
import cv2
import numpy as np
import random
import math
import time
import GlobalDef

class ControlPanel(wx.Panel):
    def __init__(self, parent, image_panel):
        super().__init__(parent)
        self.image_panel = image_panel
        self.init_ui()
        self.imgOut = None

    def init_ui(self):
        sizer = wx.BoxSizer(wx.VERTICAL)

        btn_run = wx.Button(self, label="Run")
        btn_run.Bind(wx.EVT_BUTTON, self.on_run)
        sizer.Add(btn_run, 0, wx.ALL | wx.EXPAND, 10)

        self.chc_draw = wx.Choice(self, choices=["None", "Rect"])
        self.chc_draw.Bind(wx.EVT_CHOICE, self.on_draw_mode)
        sizer.Add(self.chc_draw, 0, wx.ALL | wx.EXPAND, 10)

        SizerThrMin = wx.BoxSizer(wx.HORIZONTAL)
        staticText = wx.StaticText(self, wx.ID_ANY, "Thr Min", wx.DefaultPosition, wx.DefaultSize, 0)
        staticText.Wrap(-1)
        SizerThrMin.Add(staticText, 0, wx.ALL | wx.ALIGN_CENTER_VERTICAL, 5)
        self.m_textCtrlThrMin = wx.TextCtrl(self, wx.ID_ANY, "90", wx.DefaultPosition, wx.DefaultSize, 0)
        SizerThrMin.Add(self.m_textCtrlThrMin, 0, wx.ALL, 5)
        sizer.Add( SizerThrMin, 0, wx.ALL | wx.EXPAND, 2)

        SizerThrMax = wx.BoxSizer(wx.HORIZONTAL)
        staticText = wx.StaticText(self, wx.ID_ANY, "Thr Max", wx.DefaultPosition, wx.DefaultSize, 0)
        staticText.Wrap(-1)
        SizerThrMax.Add(staticText, 0, wx.ALL | wx.ALIGN_CENTER_VERTICAL, 5)
        self.m_textCtrlThrMax = wx.TextCtrl(self, wx.ID_ANY, "200", wx.DefaultPosition, wx.DefaultSize, 0)
        SizerThrMax.Add(self.m_textCtrlThrMax, 0, wx.ALL, 5)
        sizer.Add(SizerThrMax, 0, wx.ALL | wx.EXPAND, 2)

        SizerCircleThr1 = wx.BoxSizer(wx.HORIZONTAL)
        staticText = wx.StaticText(self, wx.ID_ANY, "Circle Thr1", wx.DefaultPosition, wx.DefaultSize, 0)
        staticText.Wrap(-1)
        SizerCircleThr1.Add(staticText, 0, wx.ALL | wx.ALIGN_CENTER_VERTICAL, 5)
        self.m_textCtrlCircleThr1 = wx.TextCtrl(self, wx.ID_ANY, "20", wx.DefaultPosition, wx.DefaultSize, 0)
        SizerCircleThr1.Add(self.m_textCtrlCircleThr1, 0, wx.ALL, 5)
        sizer.Add(SizerCircleThr1, 0, wx.ALL | wx.EXPAND, 2)

        SizerCircleThr2 = wx.BoxSizer(wx.HORIZONTAL)
        staticText = wx.StaticText(self, wx.ID_ANY, "Circle Thr2", wx.DefaultPosition, wx.DefaultSize, 0)
        staticText.Wrap(-1)
        SizerCircleThr2.Add(staticText, 0, wx.ALL | wx.ALIGN_CENTER_VERTICAL, 5)
        self.m_textCtrlCircleThr2 = wx.TextCtrl(self, wx.ID_ANY, "40", wx.DefaultPosition, wx.DefaultSize, 0)
        SizerCircleThr2.Add(self.m_textCtrlCircleThr2, 0, wx.ALL, 5)
        sizer.Add(SizerCircleThr2, 0, wx.ALL | wx.EXPAND, 2)

        SizerRadiusMin = wx.BoxSizer(wx.HORIZONTAL)
        staticText = wx.StaticText(self, wx.ID_ANY, "Circle Radius Min", wx.DefaultPosition, wx.DefaultSize, 0)
        staticText.Wrap(-1)
        SizerRadiusMin.Add(staticText, 0, wx.ALL | wx.ALIGN_CENTER_VERTICAL, 5)
        self.m_textCtrlRadiusMin = wx.TextCtrl(self, wx.ID_ANY, "90", wx.DefaultPosition, wx.DefaultSize, 0)
        SizerRadiusMin.Add(self.m_textCtrlRadiusMin, 0, wx.ALL, 5)
        sizer.Add(SizerRadiusMin, 0, wx.ALL | wx.EXPAND, 2)

        SizerRadiusMax = wx.BoxSizer(wx.HORIZONTAL)
        staticText = wx.StaticText(self, wx.ID_ANY, "Circle Radius Max", wx.DefaultPosition, wx.DefaultSize, 0)
        staticText.Wrap(-1)
        SizerRadiusMax.Add(staticText, 0, wx.ALL | wx.ALIGN_CENTER_VERTICAL, 5)
        self.m_textCtrlRadiusMax = wx.TextCtrl(self, wx.ID_ANY, "130", wx.DefaultPosition, wx.DefaultSize, 0)
        SizerRadiusMax.Add(self.m_textCtrlRadiusMax, 0, wx.ALL, 5)
        sizer.Add(SizerRadiusMax, 0, wx.ALL | wx.EXPAND, 2)

        self.SetSizer(sizer)

    def on_draw_mode(self, event):
        self.image_panel.draw_mode = self.chc_draw.GetStringSelection()

    def on_run(self, event):
        img = self.image_panel.cv_loadImage
        if img is None: return

        self.imgOut = img.copy()
        imgGray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        self.img_proc(imgGray)

    def img_proc(self, img):

        start_time = time.time()

        finalDist = 0.0
        circleDarkCenter = (0, 0)

        ret, imgPreprocessed = self.preProcessDark(img)
        circlesDark = self.findCircle(img, imgPreprocessed)

        ret, imgPreprocessed = self.preProcessLight(img)
        circlesLight = self.findCircle(img, imgPreprocessed)

        if circlesDark is not None:
            circlesDark = np.uint16(np.around(circlesDark))
            for i in circlesDark[0, :]:
                circleDarkCenter = (i[0], i[1])
                b = random.randint(0, 255)
                g = random.randint(0, 255)
                r = random.randint(0, 255)
                color = (b, g, r)
                color = (0, 255, 0)
                # 원 외곽 그리기
                cv2.circle(self.imgOut, (i[0], i[1]), i[2], color, 2)
                # 원 중심점 그리기
                cv2.circle(self.imgOut, (i[0], i[1]), 2, color, 3)

                if circlesLight is not None:
                    circlesLight = np.uint16(np.around(circlesLight))
                    for j in circlesLight[0, :]:
                        circleLightCenter = (j[0], j[1])
                        dist = math.sqrt((circleLightCenter[0] - circleDarkCenter[0]) ** 2 + (circleLightCenter[1] - circleDarkCenter[1]) ** 2)
                        if dist > 150.0:
                            continue

                        finalDist = dist

                        b = random.randint(0, 255)
                        g = random.randint(0, 255)
                        r = random.randint(0, 255)
                        color = (b, g, r)
                        color = (255, 0, 0)
                        # 원 외곽 그리기
                        cv2.circle(self.imgOut, (j[0], j[1]), j[2], color, 2)
                        # 원 중심점 그리기
                        cv2.circle(self.imgOut, (j[0], j[1]), 2, color, 3)

        end_time = time.time()
        proc_time = (end_time - start_time) * 1000  # 초 단위를 밀리초(ms)로 변환

        # 3. 텍스트 출력 (거리와 프로세싱 시간)
        dist_text = f"Distance = {finalDist:.1f} px"
        time_text = f"Proc Time = {proc_time:.1f} ms"

        cv2.putText(self.imgOut, time_text, (circleDarkCenter[0]-300, circleDarkCenter[1] - 250), cv2.FONT_HERSHEY_SIMPLEX,
                    2, (0, 0, 255), 3, cv2.LINE_AA)
        cv2.putText(self.imgOut, dist_text, (circleDarkCenter[0]-300, circleDarkCenter[1] - 200), cv2.FONT_HERSHEY_SIMPLEX,
                    2, (0, 0, 255), 3, cv2.LINE_AA)

        self.image_panel.set_cv_image(self.imgOut)

        cv2.imwrite("D:/Images/Result/Result.bmp", self.imgOut)

    def preProcessDark(self, img):
        thrMin = int(self.m_textCtrlThrMin.GetValue())
        thrMax = int(self.m_textCtrlThrMax.GetValue())

        ################## Dark Circle
        kernelOpen = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        kernelClose = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))

        ret, imgDark = cv2.threshold(img, thrMin, 255, cv2.THRESH_TRUNC)
        #ret, imgLight = cv2.threshold(img, thrMax, 255, cv2.THRESH_BINARY)

        imgMedian = cv2.medianBlur(imgDark, 11)
        imgOpen = cv2.morphologyEx(imgMedian, cv2.MORPH_OPEN, kernelOpen)
        imgClose = cv2.morphologyEx(imgOpen, cv2.MORPH_CLOSE, kernelClose)
        cv2.imwrite("D:/Images/Result/PreprocessingDark.bmp", imgClose)


        ################## White Circle
        '''
        imgBlur = cv2.GaussianBlur(imgLight, (5, 5), 2)
        imgOpen = cv2.morphologyEx(imgBlur, cv2.MORPH_OPEN, kernelOpen)
        imgClose = cv2.morphologyEx(imgOpen, cv2.MORPH_CLOSE, kernelClose)
        circlesLight = cv2.HoughCircles(imgClose, cv2.HOUGH_GRADIENT, dp=1, minDist=30,
                                        param1=50, param2=40, minRadius=radiusMin, maxRadius=radiusMax)
        
        imgLightColor = cv2.cvtColor(imgClose, cv2.COLOR_GRAY2BGR)
        #cv2.imwrite("D:/Images/Result/Light_Close.bmp", imgClose)
        '''

        return True, imgClose

    def preProcessLight(self, img):

        img_invert = cv2.bitwise_not(img)
        thrMin = int(self.m_textCtrlThrMin.GetValue())
        thrMax = int(self.m_textCtrlThrMax.GetValue())

        ################## White Circle
        kernelOpen = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        kernelClose = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))

        ret, imgLight = cv2.threshold(img_invert, 255-thrMax, 255, cv2.THRESH_TRUNC)

        imgMedian = cv2.medianBlur(imgLight, 11)
        imgOpen = cv2.morphologyEx(imgMedian, cv2.MORPH_OPEN, kernelOpen)
        imgClose = cv2.morphologyEx(imgOpen, cv2.MORPH_CLOSE, kernelClose)
        cv2.imwrite("D:/Images/Result/PreprocessingLight.bmp", imgClose)

        return True, imgClose

    def findCircle(self, img, imgPreprocessed):
        circleThr1 = int(self.m_textCtrlCircleThr1.GetValue())
        circleThr2 = int(self.m_textCtrlCircleThr2.GetValue())
        radiusMin = int(self.m_textCtrlRadiusMin.GetValue())
        radiusMax = int(self.m_textCtrlRadiusMax.GetValue())
        circles = cv2.HoughCircles(imgPreprocessed, cv2.HOUGH_GRADIENT, dp=1, minDist=50,
                                   param1=circleThr1, param2=circleThr2, minRadius=radiusMin, maxRadius=radiusMax)

        return circles