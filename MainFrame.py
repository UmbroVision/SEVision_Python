import wx
import wx.aui
import GlobalDef
from DLControlPanel import DLControlPanel
from ImagePanel import ImagePanel
from ControlPanel import ControlPanel
from LogPanel import LogPanel

class MainFrame(wx.Frame):
    def __init__(self):
        super().__init__(None, title="UmSee Python", size=(1200, 800))

        # AUI 매니저 설정 (C++ m_mgr 대응)
        self.mgr = wx.aui.AuiManager(self)

        # 패널 생성
        self.image_panel = ImagePanel(self)
        self.control_panel = ControlPanel(self, self.image_panel)
        self.DLControlPanel = DLControlPanel(self, self.image_panel)
        self.log_panel = LogPanel(self)

        GlobalDef.set_log_handler(self.log_panel.write)

        # 레이아웃 구성
        self.mgr.AddPane(self.image_panel, wx.aui.AuiPaneInfo().CenterPane().Name("Image"))
        self.mgr.AddPane(self.control_panel, wx.aui.AuiPaneInfo().Right().Caption("Control Panel").BestSize(300, 500).Layer(1))
        self.mgr.AddPane(self.DLControlPanel, wx.aui.AuiPaneInfo().Right().Caption("Deep Learning Panel").BestSize(300, 500).Layer(1))
        self.mgr.AddPane(self.log_panel, wx.aui.AuiPaneInfo().Bottom().Caption("Output Log").MinSize(500, 150).Name("Log").Layer(0))

        self.init_menu()
        self.mgr.Update()

        self.log("프로그램이 시작되었습니다.")

    def init_menu(self):
        menubar = wx.MenuBar()
        file_menu = wx.Menu()
        open_item = file_menu.Append(wx.ID_OPEN, "&Open\tCtrl+O")
        exit_item = file_menu.Append(wx.ID_EXIT, "E&xit")

        menubar.Append(file_menu, "&File")
        self.SetMenuBar(menubar)

        self.Bind(wx.EVT_MENU, self.on_open, open_item)
        self.Bind(wx.EVT_MENU, lambda e: self.Close(), exit_item)

    def on_open(self, event):
        with wx.FileDialog(self, "Open Image", wildcard="Images (*.png;*.jpg;*.bmp)|*.png;*.jpg;*.bmp",
                           style=wx.FD_OPEN | wx.FD_FILE_MUST_EXIST) as dlg:
            if dlg.ShowModal() == wx.ID_OK:
                self.image_panel.load_image(dlg.GetPath())

    def log(self, message, level="INFO"):
        GlobalDef.log(message, level)