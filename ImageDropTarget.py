import wx

class ImageDropTarget(wx.FileDropTarget):
    """C++의 CDropTarget 클래스에 대응하는 드래그 앤 드롭 처리 클래스입니다."""
    def __init__(self, panel):
        super().__init__()
        # 드롭된 파일을 처리할 대상 패널을 저장합니다.
        self.panel = panel

    def OnDropFiles(self, x, y, filenames):
        """파일이 드롭되었을 때 호출되는 콜백 함수입니다. """
        if not filenames:
            return False

        # 드롭된 파일 리스트 중 첫 번째 파일을 패널의 로드 함수로 전달합니다.
        return self.panel.load_image(filenames[0])