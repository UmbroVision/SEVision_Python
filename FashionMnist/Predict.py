import torch
from Model import Model
from DataSet import DataSet
from torch.utils.data import DataLoader

classes = [
    "T-shirt/top",
    "Trouser",
    "Pullover",
    "Dress",
    "Coat",
    "Sandal",
    "Shirt",
    "Sneaker",
    "Bag",
    "Ankle boot",
]

def predict():
    # 1. 빈 모델 객체 생성
    model = Model()

    # 2. Train.py에서 저장한 가중치 파일 불러오기
    model.load_state_dict(torch.load("fasion_mnist_model.pth"))
    model.eval()  # 모델을 평가/예측 모드로 전환 [cite: 8]

    dataset = DataSet(train=False)
    dataloader = DataLoader(dataset, batch_size=64)

    # 3. 학습 결과 확인 및 예측
    x, y = dataset[0][0], dataset[0][1]
    with torch.no_grad():  # 예측 시에는 그래디언트 계산을 끔 [cite: 8]

        prediction = model(x)
        predicted, actual = classes[prediction[0].argmax(0)], classes[y]
        print(f"Predicted: {predicted}, Actual: {actual}")

if __name__ == "__main__":
    predict()