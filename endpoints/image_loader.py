from PIL import Image
import torch
from torchvision import transforms

DEFAULT_TRANSFORMS = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
])

def load_image_as_tensor(image_path, transform=DEFAULT_TRANSFORMS):
    """
    Loads an image from disk and returns it as a torch tensor, ready for model input.
    Returns:
        torch.Tensor: The image as a tensor, shape [C, H, W], dtype uint8, values in [0,255].
    """
    img = Image.open(image_path).convert('RGB')
    if transform:
        tensor: torch.Tensor = transform(img)  # type: ignore
        tensor = (tensor * 255).to(torch.uint8)  # type: ignore
        return tensor
    else:
        raise ValueError("No transform provided for image loading.") 