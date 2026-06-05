from torch.utils.data import Dataset
from torchvision import datasets
from torchvision.transforms import ToTensor

class DataSet(Dataset):
    def __init__(self, train = True):
        self.data = datasets.FashionMNIST(root='data', train=train, download=True, transform=ToTensor())

    def __len__(self):
        return len(self.data)

    def __getitem__(self, idx):
        return self.data[idx]
