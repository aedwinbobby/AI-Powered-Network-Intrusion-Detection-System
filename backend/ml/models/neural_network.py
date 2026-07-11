"""
PyTorch Neural Network model trainer.
Optional — only used if torch is installed.
"""

import numpy as np

from backend.app.utils.logger import get_logger

logger = get_logger(__name__)


def is_available() -> bool:
    """Check if PyTorch is installed."""
    try:
        import torch  # noqa: F401
        return True
    except ImportError:
        return False


class NIDSNet:
    """Simple feedforward neural network for intrusion detection."""

    def __init__(self, input_dim: int, n_classes: int):
        if not is_available():
            raise ImportError("PyTorch is not installed")

        import torch
        import torch.nn as nn

        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

        self.model = nn.Sequential(
            nn.Linear(input_dim, 256),
            nn.BatchNorm1d(256),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(256, 128),
            nn.BatchNorm1d(128),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(128, 64),
            nn.ReLU(),
            nn.Linear(64, n_classes),
        ).to(self.device)

        self.n_classes = n_classes
        self.input_dim = input_dim

    def fit(self, X: np.ndarray, y: np.ndarray, epochs: int = 30, batch_size: int = 512, lr: float = 0.001):
        import torch
        import torch.nn as nn
        from torch.utils.data import DataLoader, TensorDataset

        X_tensor = torch.FloatTensor(X).to(self.device)
        y_tensor = torch.LongTensor(y).to(self.device)
        dataset = TensorDataset(X_tensor, y_tensor)
        loader = DataLoader(dataset, batch_size=batch_size, shuffle=True)

        criterion = nn.CrossEntropyLoss()
        optimizer = torch.optim.Adam(self.model.parameters(), lr=lr)
        scheduler = torch.optim.lr_scheduler.StepLR(optimizer, step_size=10, gamma=0.5)

        self.model.train()
        for epoch in range(epochs):
            total_loss = 0
            correct = 0
            total = 0

            for batch_X, batch_y in loader:
                optimizer.zero_grad()
                outputs = self.model(batch_X)
                loss = criterion(outputs, batch_y)
                loss.backward()
                optimizer.step()

                total_loss += loss.item()
                _, predicted = torch.max(outputs, 1)
                correct += (predicted == batch_y).sum().item()
                total += batch_y.size(0)

            scheduler.step()

            if (epoch + 1) % 5 == 0:
                acc = correct / total
                logger.info(
                    f"Epoch [{epoch + 1}/{epochs}] "
                    f"Loss: {total_loss / len(loader):.4f}, "
                    f"Accuracy: {acc:.4f}"
                )

    def predict(self, X: np.ndarray) -> np.ndarray:
        import torch

        self.model.eval()
        with torch.no_grad():
            X_tensor = torch.FloatTensor(X).to(self.device)
            outputs = self.model(X_tensor)
            _, predicted = torch.max(outputs, 1)
            return predicted.cpu().numpy()

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        import torch

        self.model.eval()
        with torch.no_grad():
            X_tensor = torch.FloatTensor(X).to(self.device)
            outputs = self.model(X_tensor)
            probas = torch.softmax(outputs, dim=1)
            return probas.cpu().numpy()

    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        predictions = self.predict(X)
        return float(np.mean(predictions == y))


class NNWrapper:
    """Sklearn-compatible wrapper around NIDSNet for consistent interface."""

    def __init__(self, input_dim: int, n_classes: int):
        self.net = NIDSNet(input_dim, n_classes)
        self.classes_ = np.arange(n_classes)

    def fit(self, X, y):
        self.net.fit(X, y)
        return self

    def predict(self, X):
        return self.net.predict(X)

    def predict_proba(self, X):
        return self.net.predict_proba(X)

    def score(self, X, y):
        return self.net.score(X, y)


def train_neural_network(
    X_train: np.ndarray,
    y_train: np.ndarray,
    epochs: int = 30,
    batch_size: int = 512,
    learning_rate: float = 0.001,
):
    """
    Train a PyTorch neural network classifier.

    Args:
        X_train: Training features (scaled).
        y_train: Training labels.
        epochs: Number of training epochs.
        batch_size: Mini-batch size.
        learning_rate: Learning rate.

    Returns:
        Trained NNWrapper (sklearn-compatible).
    """
    if not is_available():
        logger.warning("PyTorch not installed. Skipping neural network.")
        return None

    input_dim = X_train.shape[1]
    n_classes = len(np.unique(y_train))

    logger.info(
        f"Training Neural Network: input_dim={input_dim}, "
        f"n_classes={n_classes}, epochs={epochs}"
    )

    wrapper = NNWrapper(input_dim, n_classes)
    wrapper.fit(X_train, y_train)

    train_accuracy = wrapper.score(X_train, y_train)
    logger.info(f"Neural Network training accuracy: {train_accuracy:.4f}")

    return wrapper
