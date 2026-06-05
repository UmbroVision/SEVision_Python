import torch
from torch import nn
from torch.utils.data import DataLoader
from torchvision import datasets
from torchvision.transforms import ToTensor
import GlobalDef

class FashionMnist(nn.Module):
    def __init__(self):
        super().__init__()

        self.device = (
            "cuda" if torch.cuda.is_available() else
            "mps" if torch.backends.mps.is_available() else "cpu"
        )
        GlobalDef.log(f"Using {self.device} device")

        self.batch_size = 64
        self.learning_rate = 1e-2

        self.flatten = nn.Flatten()
        self.linear_relu_stack = nn.Sequential(
            nn.Linear(28 * 28, 512),
            nn.ReLU(),
            nn.Dropout(p=0.4),
            nn.Linear(512, 512),
            nn.ReLU(),
            nn.Dropout(p=0.4),
            nn.Linear(512, 512),
            nn.ReLU(),
            nn.Dropout(p=0.4),
            nn.Linear(512, 10),
        )

        self.to(self.device)

        self.loss_fn = nn.CrossEntropyLoss()
        self.optimizer = torch.optim.SGD(self.parameters(), lr=self.learning_rate)

        self.training_data = None
        self.test_data = None

    def forward(self, x):
        x = self.flatten(x)
        logits = self.linear_relu_stack(x)
        return logits

    def loadTrainingData(self):
        GlobalDef.log("Downloading Test Data...")
        self.training_data = datasets.FashionMNIST(
            root="data",
            train=True,
            download=True,
            transform=ToTensor()
        )

    def loadTestData(self):
        self.test_data = datasets.FashionMNIST(
            root="data",
            train=False,
            download=True,
            transform=ToTensor()
        )

    def learn(self, epochs=5):
        if self.training_data is None:
            self.loadTrainingData()
        if self.test_data is None:
            self.loadTestData()

        train_dataloader = DataLoader(self.training_data, self.batch_size, shuffle=True)

        GlobalDef.log(f"학습 시작 (Total Epochs: {epochs})", "WARNING")

        for t in range(epochs):
            self.train()  # 학습 모드
            size = len(train_dataloader.dataset)

            for batch, (X, y) in enumerate(train_dataloader):
                X, y = X.to(self.device), y.to(self.device)

                # 예측 및 손실 계산
                pred = self(X)
                loss = self.loss_fn(pred, y)

                # 역전파
                self.optimizer.zero_grad()
                loss.backward()
                self.optimizer.step()

                if batch % 100 == 0:
                    loss_val, current = loss.item(), batch * self.batch_size + len(X)
                    GlobalDef.log(f"Epoch {t + 1} [{current:>5d}/{size:>5d}] - Loss: {loss_val:>7f}")

            # 한 에포크가 끝나면 성능 테스트 수행
            self.test()

        GlobalDef.log("모든 학습 과정이 완료되었습니다.", "INFO")

    def test(self):
        if self.test_data is None:
            self.loadTestData()

        test_dataloader = DataLoader(self.test_data, self.batch_size)
        size = len(test_dataloader.dataset)
        num_batches = len(test_dataloader)

        self.eval()
        test_loss, correct = 0, 0

        with torch.no_grad():
            for X, y in test_dataloader:
                X, y = X.to(self.device), y.to(self.device)
                pred = self(X)
                test_loss += self.loss_fn(pred, y).item()
                correct += (pred.argmax(1) == y).type(torch.float).sum().item()

        test_loss /= num_batches
        correct /= size
        GlobalDef.log(f"Test Result: Accuracy: {(100 * correct):>0.1f}%, Avg loss: {test_loss:>8f}")


    def predict(self):
        if self.test_data is None:
            return

        sample_idx = torch.randint(len(self.test_data), size=(1,)).item()
        img, label = self.test_data[sample_idx]
        img = img.to(self.device)
        self.eval()
        with torch.no_grad():
            input_img = img.unsqueeze(0).to(self.device)
            pred = self(input_img)

        return img, pred