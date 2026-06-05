import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
from DataSet import DataSet
from Model import Model

def train():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    dataset = DataSet(train=True)
    # batch_size=64로 설정하여 전체 데이터를 하나의 배치로 처리 (shuffle은 데이터를 섞어줌)
    dataloader = DataLoader(dataset, batch_size=64, shuffle=True)

    # 2. 모델 로드
    model = Model().to(device)

    # 3. 손실 함수(Loss) 및 옵티마이저(Optimizer) 설정
    # Mean Squared Error (평균제곱오차) 사용
    criterion = nn.CrossEntropyLoss()
    # Stochastic Gradient Descent (확률적 경사하강법), 학습률(lr)은 0.001
    optimizer = optim.SGD(model.parameters(), lr=1e-3)

    # 4. 모델 학습 (Training Loop)
    epochs = 50
    for epoch in range(epochs):
        # 데이터로더를 통해 배치 단위로 데이터를 가져옴
        for batch_X, batch_y in dataloader:
            optimizer.zero_grad()  # 이전 루프의 기울기 초기화 [cite: 6]

            # 순전파: 예측값 계산
            predictions = model(batch_X)

            # 손실 계산
            loss = criterion(predictions, batch_y)

            # 역전파: 기울기 계산 및 가중치 업데이트
            loss.backward()  # 가중치들이 움직일 방향(기울기) 자동 계산 [cite: 7]
            optimizer.step()  # 가중치(W)와 편향(b) 업데이트

        # 1번마다 학습 상태 출력
        print(f"Epoch [{epoch + 1}/{epochs}], Loss: {loss.item():.4f}")

    # 학습된 모델의 가중치(Weights) 파일 저장
    torch.save(model.state_dict(), "fasion_mnist_model.pth")
    print("모델 저장 완료: linear_model.pth")

if __name__ == "__main__":
    train()



