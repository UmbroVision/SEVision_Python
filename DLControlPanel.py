import wx
import cv2
import GlobalDef
import threading
from FashionMnist import FashionMnist
import matplotlib.pyplot as plt

class DLControlPanel(wx.Panel):
    def __init__(self, parent, image_panel):
        super().__init__(parent)
        self.image_panel = image_panel
        self.init_ui()

    def init_ui(self):
        sizer = wx.BoxSizer(wx.VERTICAL)

        self.chc_algo = wx.Choice(self, choices=["FashionMnist"])
        self.chc_algo.SetSelection(0)
        sizer.Add(self.chc_algo, 0, wx.ALL | wx.EXPAND, 10)

        btn_learn = wx.Button(self, label="Learn")
        btn_learn.Bind(wx.EVT_BUTTON, self.on_learn)
        sizer.Add(btn_learn, 0, wx.ALL | wx.EXPAND, 5)

        btn_saveModel = wx.Button(self, label="Save Model")
        btn_saveModel.Bind(wx.EVT_BUTTON, self.on_saveModel)
        sizer.Add(btn_saveModel, 0, wx.ALL | wx.EXPAND, 5)

        btn_loadModel = wx.Button(self, label="load Model")
        btn_loadModel.Bind(wx.EVT_BUTTON, self.on_loadModel)
        sizer.Add(btn_loadModel, 0, wx.ALL | wx.EXPAND, 5)

        btn_predict = wx.Button(self, label="Predict")
        btn_predict.Bind(wx.EVT_BUTTON, self.on_predict)
        sizer.Add(btn_predict, 0, wx.ALL | wx.EXPAND, 5)

        self.SetSizer(sizer)

    def on_learn(self, event):
        idx = self.chc_algo.GetSelection()

        self.fm = FashionMnist()

        def run():
            try:
                self.fm.learn(10)
                self.fm.test()  # 학습 후 테스트까지 실행
            except Exception as e:
                GlobalDef.log(f"Error: {e}", "ERROR")

        t = threading.Thread(target=run)
        t.daemon = True
        t.start()

    def on_saveModel(self, event):
        return

    def on_loadModel(self, event):
        return

    def on_predict(self, event):
        labels_map = {
            0: "T-Shirt",
            1: "Trouser",
            2: "Pullover",
            3: "Dress",
            4: "Coat",
            5: "Sandal",
            6: "Shirt",
            7: "Sneaker",
            8: "Bag",
            9: "Ankle Boot",
        }
        figure = plt.figure(figsize=(8, 8))
        cols, rows = 3, 3
        for i in range(1, cols * rows + 1):
            # predict()에서 텐서 이미지와 예측 결과(Logits)를 받아옴
            img, pred = self.fm.predict()

            # 예측된 클래스 번호 추출
            predicted_label = pred.argmax(1).item()

            figure.add_subplot(rows, cols, i)
            plt.title(labels_map[predicted_label])  # 정수 인덱스로 맵 참조
            plt.axis("off")
            plt.imshow(img.cpu().squeeze(), cmap="gray")

        plt.tight_layout()
        plt.show()
        return