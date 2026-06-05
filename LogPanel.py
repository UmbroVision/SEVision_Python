import wx
import datetime

class LogPanel(wx.Panel):
    def __init__(self, parent):
        super().__init__(parent)

        # 멀티라인, 읽기 전용, 리치 텍스트 스타일
        self.log_ctrl = wx.TextCtrl(self, style=wx.TE_MULTILINE | wx.TE_READONLY | wx.TE_RICH2)

        # 폰트 설정 (가독성을 위해 고정폭 폰트 권장)
        font = wx.Font(10, wx.FONTFAMILY_TELETYPE, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL)
        self.log_ctrl.SetFont(font)

        sizer = wx.BoxSizer(wx.VERTICAL)
        sizer.Add(self.log_ctrl, 1, wx.EXPAND)
        self.SetSizer(sizer)

    def write(self, message, level="INFO"):
        timestamp = datetime.datetime.now().strftime("[%H:%M:%S]")
        full_message = f"{timestamp} [{level}] {message}\n"

        # 레벨에 따른 색상 변경
        if level == "ERROR":
            self.log_ctrl.SetDefaultStyle(wx.TextAttr(wx.RED))
        elif level == "WARNING":
            self.log_ctrl.SetDefaultStyle(wx.TextAttr(wx.BLUE))
        else:
            self.log_ctrl.SetDefaultStyle(wx.TextAttr(wx.BLACK))

        self.log_ctrl.AppendText(full_message)
        self.log_ctrl.SetDefaultStyle(wx.TextAttr(wx.BLACK))  # 스타일 리셋
        self.log_ctrl.ShowPosition(self.log_ctrl.GetLastPosition())  # 자동 스크롤