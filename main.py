import wx
from MainFrame import MainFrame

class UmSeeApp(wx.App):
    def OnInit(self):
        self.frame = MainFrame()
        self.frame.Show()
        return True

if __name__ == "__main__":
    app = UmSeeApp()
    app.MainLoop()