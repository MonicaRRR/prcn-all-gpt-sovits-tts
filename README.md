# Princess Connect! Re:Dive — All-Character GPT-SoVITS v2 TTS Models & Local HTTP API

《公主连结 Re:Dive》**全角色** GPT-SoVITS v2 微调语音合成模型仓库 + 统一本地 FastAPI HTTP 服务。

由于全角色权重总体积达 30+ GB（远超 Git 100 MB 单文件限制与 Git LFS 免费额度），本仓库采用 **Git 仓库托管代码/参考池/下载脚本 + GitHub Releases 托管全角色模型权重包（免 LFS 限额、单文件直链高速下载）** 的架构。

## 已上传角色（`weights-v1`）

首批已上传 **22 个完整角色模型**（含主角骑士君/佑树、纯白之翼与活动主要角色及 NPC，总计 ~5.0 GB），完整列表见 [`models_index.json`](models_index.json)：

- **主角**：`0001_ユウキ`（骑士君 / 佑树，CV：阿部敦）
- **主要角色**：`1053_モニカ`、`1047_ジュン`、`1045_クウカ`、`1037_トモ`、`1038_シオリ`、`1014_カスミ`、`1055_アユミ`、`1008_ユキ`、`monika`、`ninon`
- **剧情重要 NPC / 路人**：`9001_モーラ`（莫拉）、`9013_ヴォルガーノ`、`9017_カズマサ`、`9022_ゴウシン`、`9101_男性`、`9102_女性`、`9103_女の子`、`9104_男の子`、`9105_店主`、`9106_店員`、`9113_兵士`

## 一键在 Google Colab 同步剩余 100+ 角色到本仓库

如果你在 Google Drive（`/content/drive/MyDrive/prcn_gsv_all`）中还有 Colab 训练好的其余 100+ 个角色，只需在 Colab 中新建一个 Cell 运行以下命令，即可利用 Google 机房高速带宽直接把剩余全部角色打包上传到本仓库 Releases（自动跳过已上传角色，不占用本机流量与硬盘）：

```python
from google.colab import drive
drive.mount('/content/drive')

!git clone https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts.git /content/prcn-tts-repo
# 填入拥有 repo 权限的 GitHub Personal Access Token (ghp_...)
!GITHUB_TOKEN="ghp_YOUR_TOKEN_HERE" python3 /content/prcn-tts-repo/scripts/upload_from_colab.py \
    --drive-root /content/drive/MyDrive/prcn_gsv_all \
    --repo MonicaRRR/prcn-all-gpt-sovits-tts \
    --tag weights-v1
```

## 快速下载模型并启动本地 TTS API

1. 克隆仓库并下载所需角色权重（或全部角色）：
   ```bash
   git clone https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts.git
   cd prcn-all-gpt-sovits-tts

   # 查看 Releases 中全部可用角色
   python3 scripts/download_models.py --list

   # 仅下载指定角色（如佑树 0001、莫妮卡 1053、莫拉 9001）
   python3 scripts/download_models.py --only 0001 1053 9001

   # 或一键下载全部已发布角色
   python3 scripts/download_models.py
   ```

2. 启动本地 FastAPI 服务（需已安装 [GPT-SoVITS v2](https://github.com/RVC-Boss/GPT-SoVITS) 及 `fastapi`、`uvicorn`、`soundfile`）：
   ```bash
   python3 server/tts_server.py \
     --gsv-dir /path/to/GPT-SoVITS \
     --models-dir . \
     --host 127.0.0.1 \
     --port 9880
   ```

## API 调用示例

- `GET /health` — 服务状态
- `GET /characters` — 查看当前已加载的全部角色及可用情绪
- `POST /reload` — 热重载权重目录
- `POST /tts` — 语音合成（支持 `ja` / `zh` / `en`，`wav` / `mp3` / `ogg`，按角色 slug / 日文名 / 4 位 ID / 常用别名自动热切换模型）

```bash
curl -X POST http://127.0.0.1:9880/tts \
  -H "Content-Type: application/json" \
  -d '{
    "character": "骑士君",
    "text": "モニカ、大丈夫？僕がそばにいるから、もう一人じゃないよ。",
    "text_lang": "ja",
    "emotion": "normal",
    "speed": 1.0,
    "format": "wav"
  }' \
  --output yuuki.wav
```

Python 客户端示例见 [`server/client_example.py`](server/client_example.py)。

## 免责声明

本仓库模型仅供个人学习、同人二创与非商业技术研究使用，严禁用于任何商业用途或违法违规场景。角色与原声版权归 Cygames 及相关版权方所有。
