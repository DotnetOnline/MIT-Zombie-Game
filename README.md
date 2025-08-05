# MIT BWSI SGAI_2025

Link to our project's presentation: https://youtu.be/wi5XMJyoz6E

Dependencies:
- Pandas
  - `pip3 install pandas`
- Numpy
  - `pip3 install numpy`
- PIL
  - `pip3 install pillow`
- TKinter
  - `pip3 install tk`
- Pytorch 
  - `pip3 install pytorch`
- OpenAI Gym (for RL)
  - `pip3 install gym==0.26.2`
- Timm (for SOTA computer vision models)
  - `pip3 install timm`
- Stable-Baselines3 (for RL algorithms)
  - `pip3 install stable-baselines3`
- Requests (for data submission)
  - `pip3 install requests`
- Firebase Admin SDK (for data logging)
  - `pip3 install firebase-admin`

To run, type ```python3 main.py``` in the terminal.


Alternatively:
Set up new Conda environment with:
```
conda config --add channels conda-forge 
conda create -n BWSI_2025 python=3.9 pandas numpy pillow tk pytorch pyyaml torchvision gym timm
pip3 install stable-baselines3 requests firebase-admin
```
