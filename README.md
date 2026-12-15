# 👸 Princess Connect! Re:Dive — 全角色 GPT-SoVITS v2 语音合成模型库 & 本地 HTTP API

[![Public Repo](https://img.shields.io/badge/GitHub-Public-brightgreen)](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts)
[![Models](https://img.shields.io/badge/Trained%20Characters-166-blue)](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/tag/weights-v1)
[![Framework](https://img.shields.io/badge/TTS-GPT--SoVITS%20v2-orange)](https://github.com/RVC-Boss/GPT-SoVITS)

收录《公主连结 Re:Dive》**166 个角色**（含主角骑士君/佑树、120 名可玩角色、莫拉及 40+ 剧情 NPC/路人声线，总权重体积约 **37.4 GB**）的 GPT-SoVITS v2 微调模型（GPT 12 epochs + SoVITS 8 epochs）、多情绪参考音频池，以及开箱即用的本地 FastAPI HTTP 语音合成服务。

> 💡 **托管说明**：所有 `.ckpt` / `.pth` 权重与参考音频均按角色打包为独立 `.zip` 托管在 [GitHub Releases (`weights-v1`)](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/tag/weights-v1)（无 Git LFS 流量限额，支持单角色按需高速直链下载）。

---

## 🚀 三步快速上手（小白友好）

### 第 1 步：准备 GPT-SoVITS v2 环境
先克隆并安装官方 [GPT-SoVITS](https://github.com/RVC-Boss/GPT-SoVITS)（需下载好 v2 底模 `gsv-v2final-pretrained`、`chinese-hubert-base`、`chinese-roberta-wwm-ext-large`），并在同一个 Python 环境中安装 API 依赖与 `ffmpeg`：

```bash
pip install fastapi uvicorn soundfile requests
# macOS 安装 ffmpeg：brew install ffmpeg
# Ubuntu/Debian：sudo apt install ffmpeg
```

### 第 2 步：克隆本仓库并按需下载角色模型
```bash
git clone https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts.git
cd prcn-all-gpt-sovits-tts

# 1）查看全部可下载角色列表
python3 scripts/download_models.py --list

# 2）按需下载指定角色（支持 4 位 ID 或日文名，例如：佑树 0001、莫妮卡 1053、可可萝 1059、莫拉 9001）
python3 scripts/download_models.py --only 0001 1053 1059 9001

# 3）或者一键下载全部 166 个角色（约 37.4 GB，支持断点续下）
python3 scripts/download_models.py
```

### 第 3 步：启动本地 HTTP TTS 服务
```bash
python3 server/tts_server.py \
  --gsv-dir /path/to/GPT-SoVITS \
  --models-dir . \
  --host 127.0.0.1 \
  --port 9880
```
- 自动检测硬件加速：**NVIDIA CUDA / Apple Silicon MPS / CPU**（也可通过 `--device cuda|mps|cpu` 手动指定）。
- 启动后自动扫描 `weights/` 与 `reference_pool/`，调用任意角色时自动热切换权重，线程安全。

---

## 📡 本地 HTTP API 接口文档

服务默认监听 `http://127.0.0.1:9880`：

| 接口 | 方法 | 说明 |
| :--- | :--- | :--- |
| `/health` | `GET` | 健康检查，返回当前设备与已加载角色数量 |
| `/characters` | `GET` | 列出本地已下载的所有角色 `slug`、ID 与可用情绪列表 |
| `/reload` | `POST` | 新下载角色后无需重启，热重载模型列表 |
| `/tts` | `POST` | 文本转语音合成，直接返回音频二进制流（WAV / MP3 / OGG） |

### `POST /tts` 请求参数（JSON）

| 参数 | 类型 | 默认值 | 说明 |
| :--- | :--- | :--- | :--- |
| `character` | `string` | **必填** | 支持完整 slug（`0001_ユウキ`、`1053_モニカ`）、4 位 ID（`0001`、`1053`）、日文名（`モニカ`）或常用别名（`yuuki` / `骑士君` / `佑树` / `monika` / `ninon`） |
| `text` | `string` | **必填** | 要合成的文本（1–600 字符） |
| `text_lang` | `string` | `"ja"` | 目标语言：`"ja"` / `"zh"` / `"en"` / `"all_ja"` / `"all_zh"` |
| `emotion` | `string` | `"normal"` | 情绪标签（`normal` / `joy` / `anger` / `sad` / `surprised`，不存在时自动回退到 `normal`） |
| `speed` | `float` | `1.0` | 语速 `0.5`–`2.0`（内部采用 ffmpeg `atempo` 安全变速，避免长句截断） |
| `format` | `string` | `"wav"` | 输出音频格式：`"wav"` / `"mp3"` / `"ogg"` |
| `seed` | `int` | `42` | 随机种子（固定种子可复现一致的语气） |
| `temperature` | `float` | `0.9` | 采样温度 `0.1`–`1.5` |

### `curl` 调用示例
```bash
# 骑士君（佑树）日语合成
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

# 莫妮卡中文跨语种合成
curl -X POST http://127.0.0.1:9880/tts \
  -H "Content-Type: application/json" \
  -d '{
    "character": "1053_モニカ",
    "text": "阁下，今天的巡逻任务也请多多指教！",
    "text_lang": "zh",
    "emotion": "joy",
    "format": "mp3"
  }' \
  --output monika.mp3
```

### Python 调用示例
```python
import requests

resp = requests.post(
    "http://127.0.0.1:9880/tts",
    json={
        "character": "yuuki",       # 支持 "骑士君" / "佑树" / "0001" / "1053_モニカ" 等
        "text": "莫妮卡，别怕，我一直都在你身边。",
        "text_lang": "zh",
        "emotion": "normal",
        "speed": 1.0,
        "format": "mp3",
    },
    timeout=120,
)
resp.raise_for_status()
with open("yuuki.mp3", "wb") as f:
    f.write(resp.content)
```
更多示例见 [`server/client_example.py`](server/client_example.py)；试听样本见 [`samples/`](samples/)。

---

## 📦 全部已发布角色列表（共 166 个）

<details open>
<summary><b>点击展开 / 收起全部 166 个角色直链下载表</b></summary>

| ID | Slug | 日文名 | 中文名/备注 | 支持情绪 | 体积 | 直链下载 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `0001` | `0001_ユウキ` | ユウキ | 佑树 / 骑士君（主角） | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_0001.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_0001.zip) |
| `1001` | `1001_ヒヨリ` | ヒヨリ | 日和莉 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1001.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1001.zip) |
| `1002` | `1002_ユイ` | ユイ | 优衣 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1002.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1002.zip) |
| `1003` | `1003_レイ` | レイ | 怜 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1003.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1003.zip) |
| `1004` | `1004_ミソギ` | ミソギ | 未奏希 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1004.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1004.zip) |
| `1005` | `1005_マツリ` | マツリ | 茉莉 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1005.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1005.zip) |
| `1006` | `1006_アカリ` | アカリ | 茜里 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1006.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1006.zip) |
| `1007` | `1007_ミヤコ` | ミヤコ | 宫子 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1007.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1007.zip) |
| `1008` | `1008_ユキ` | ユキ | 雪 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1008.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1008.zip) |
| `1009` | `1009_アンナ` | アンナ | 杏奈 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1009.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1009.zip) |
| `1010` | `1010_マホ` | マホ | 真步 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1010.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1010.zip) |
| `1011` | `1011_リノ` | リノ | 璃乃 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1011.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1011.zip) |
| `1012` | `1012_ハツネ` | ハツネ | 初音 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1012.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1012.zip) |
| `1013` | `1013_ナナカ` | ナナカ | 七七香 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1013.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1013.zip) |
| `1014` | `1014_カスミ` | カスミ | 霞 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1014.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1014.zip) |
| `1015` | `1015_ミサト` | ミサト | 美里 | joy, normal, sad, surprised | 230 MB | [下载 `prcn_1015.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1015.zip) |
| `1016` | `1016_スズナ` | スズナ | 铃奈 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1016.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1016.zip) |
| `1017` | `1017_カオリ` | カオリ | 香织 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1017.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1017.zip) |
| `1018` | `1018_イオ` | イオ | 伊绪 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1018.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1018.zip) |
| `1020` | `1020_ミミ` | ミミ | 美美 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1020.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1020.zip) |
| `1021` | `1021_クルミ` | クルミ | 胡桃 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1021.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1021.zip) |
| `1022` | `1022_ヨリ` | ヨリ | 依里 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1022.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1022.zip) |
| `1023` | `1023_アヤネ` | アヤネ | 绫音 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1023.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1023.zip) |
| `1025` | `1025_スズメ` | スズメ | 铃莓 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1025.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1025.zip) |
| `1026` | `1026_リン` | リン | 铃 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1026.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1026.zip) |
| `1027` | `1027_エリコ` | エリコ | 惠理子 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1027.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1027.zip) |
| `1028` | `1028_サレン` | サレン | 咲恋 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1028.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1028.zip) |
| `1029` | `1029_ノゾミ` | ノゾミ | 望 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1029.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1029.zip) |
| `1030` | `1030_ニノン` | ニノン | 妮侬 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1030.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1030.zip) |
| `1031` | `1031_シノブ` | シノブ | 秋乃 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1031.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1031.zip) |
| `1032` | `1032_アキノ` | アキノ | 美冬 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1032.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1032.zip) |
| `1033` | `1033_マヒル` | マヒル | 栞 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1033.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1033.zip) |
| `1034` | `1034_ユカリ` | ユカリ | 优花梨 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1034.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1034.zip) |
| `1036` | `1036_キョウカ` | キョウカ | 镜华 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1036.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1036.zip) |
| `1037` | `1037_トモ` | トモ | 智 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1037.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1037.zip) |
| `1038` | `1038_シオリ` | シオリ | 栞 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1038.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1038.zip) |
| `1040` | `1040_アオイ` | アオイ | 碧 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1040.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1040.zip) |
| `1042` | `1042_チカ` | チカ | 千歌 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1042.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1042.zip) |
| `1043` | `1043_マコト` | マコト | 真琴 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1043.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1043.zip) |
| `1044` | `1044_イリヤ` | イリヤ | 伊莉亚 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1044.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1044.zip) |
| `1045` | `1045_クウカ` | クウカ | 空花 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1045.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1045.zip) |
| `1046` | `1046_タマキ` | タマキ | 珠希 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1046.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1046.zip) |
| `1047` | `1047_ジュン` | ジュン | 纯 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1047.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1047.zip) |
| `1048` | `1048_ミフユ` | ミフユ | 深月 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1048.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1048.zip) |
| `1049` | `1049_シズル` | シズル | 静流 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1049.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1049.zip) |
| `1050` | `1050_ミサキ` | ミサキ | 美咲 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1050.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1050.zip) |
| `1051` | `1051_ミツキ` | ミツキ | 纺希 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1051.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1051.zip) |
| `1052` | `1052_リマ` | リマ | 莉玛 | joy, normal, sad, surprised | 230 MB | [下载 `prcn_1052.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1052.zip) |
| `1053` | `1053_モニカ` | モニカ | 莫妮卡 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1053.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1053.zip) |
| `1054` | `1054_ツムギ` | ツムギ | 姬塔 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1054.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1054.zip) |
| `1055` | `1055_アユミ` | アユミ | 步未 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1055.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1055.zip) |
| `1056` | `1056_ルカ` | ルカ | 流夏 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1056.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1056.zip) |
| `1057` | `1057_ジータ` | ジータ | 吉塔 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1057.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1057.zip) |
| `1058` | `1058_ペコリーヌ` | ペコリーヌ | 佩可莉姆 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1058.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1058.zip) |
| `1059` | `1059_コッコロ` | コッコロ | 可可萝 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1059.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1059.zip) |
| `1060` | `1060_キャル` | キャル | 凯露 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1060.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1060.zip) |
| `1061` | `1061_ムイミ` | ムイミ | 矛依未 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1061.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1061.zip) |
| `1063` | `1063_アリサ` | アリサ | 亚里莎 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1063.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1063.zip) |
| `1064` | `1064_シェフィ` | シェフィ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1064.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1064.zip) |
| `1065` | `1065_カヤ` | カヤ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1065.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1065.zip) |
| `1066` | `1066_イノリ` | イノリ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1066.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1066.zip) |
| `1067` | `1067_ホマレ` | ホマレ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1067.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1067.zip) |
| `1068` | `1068_ラビリスタ` | ラビリスタ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1068.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1068.zip) |
| `1069` | `1069_カイザーインサイト` | カイザーインサイト | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1069.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1069.zip) |
| `1070` | `1070_ネネカ` | ネネカ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1070.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1070.zip) |
| `1071` | `1071_クリスティーナ` | クリスティーナ | 克莉丝提娜 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1071.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1071.zip) |
| `1092` | `1092_アン` | アン | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1092.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1092.zip) |
| `1093` | `1093_ルゥ` | ルゥ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1093.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1093.zip) |
| `1094` | `1094_グレア` | グレア | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1094.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1094.zip) |
| `1097` | `1097_レム` | レム | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1097.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1097.zip) |
| `1098` | `1098_ラム` | ラム | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1098.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1098.zip) |
| `1099` | `1099_エミリア` | エミリア | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1099.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1099.zip) |
| `1108` | `1108_クロエ` | クロエ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1108.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1108.zip) |
| `1109` | `1109_チエル` | チエル | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1109.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1109.zip) |
| `1110` | `1110_ユニ` | ユニ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1110.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1110.zip) |
| `1114` | `1114_ルナ` | ルナ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1114.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1114.zip) |
| `1124` | `1124_ウヅキ` | ウヅキ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1124.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1124.zip) |
| `1126` | `1126_ミオ` | ミオ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1126.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1126.zip) |
| `1180` | `1180_クレジッタ` | クレジッタ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1180.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1180.zip) |
| `1181` | `1181_ランファ` | ランファ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1181.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1181.zip) |
| `1182` | `1182_ミソラ` | ミソラ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1182.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1182.zip) |
| `1185` | `1185_カリン` | カリン | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1185.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1185.zip) |
| `1186` | `1186_ネビア` | ネビア | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1186.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1186.zip) |
| `1223` | `1223_ヴァンピィ` | ヴァンピィ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1223.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1223.zip) |
| `1230` | `1230_アメス` | アメス | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1230.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1230.zip) |
| `1233` | `1233_ネア` | ネア | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1233.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1233.zip) |
| `1256` | `1256_ビカラ` | ビカラ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1256.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1256.zip) |
| `1258` | `1258_リリ` | リリ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1258.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1258.zip) |
| `1260` | `1260_クリア` | クリア | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1260.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1260.zip) |
| `1261` | `1261_プレシア` | プレシア | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1261.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1261.zip) |
| `1264` | `1264_クローチェ` | クローチェ | - | joy, normal, surprised | 230 MB | [下载 `prcn_1264.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1264.zip) |
| `1265` | `1265_ライラエル` | ライラエル | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1265.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1265.zip) |
| `1277` | `1277_リンド` | リンド | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1277.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1277.zip) |
| `1278` | `1278_ヴルム` | ヴルム | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1278.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1278.zip) |
| `1290` | `1290_エリス` | エリス | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1290.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1290.zip) |
| `1296` | `1296_アネモネ` | アネモネ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1296.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1296.zip) |
| `1297` | `1297_ネフィ＝ネラ` | ネフィ＝ネラ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1297.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1297.zip) |
| `1300` | `1300_ヤマト` | ヤマト | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1300.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1300.zip) |
| `1301` | `1301_ワカナ` | ワカナ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1301.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1301.zip) |
| `1302` | `1302_フブキ` | フブキ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1302.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1302.zip) |
| `1309` | `1309_クルル` | クルル | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1309.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1309.zip) |
| `1320` | `1320_エキドナ` | エキドナ | - | joy, normal, sad, surprised | 230 MB | [下载 `prcn_1320.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1320.zip) |
| `1323` | `1323_ルイズマリー` | ルイズマリー | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1323.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1323.zip) |
| `1324` | `1324_イロハ` | イロハ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1324.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1324.zip) |
| `1325` | `1325_ソノ` | ソノ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1325.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1325.zip) |
| `1330` | `1330_グレイス` | グレイス | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1330.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1330.zip) |
| `1331` | `1331_ヴァイオレット` | ヴァイオレット | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1331.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1331.zip) |
| `1336` | `1336_メドゥーサ` | メドゥーサ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1336.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1336.zip) |
| `1340` | `1340_フィオ` | フィオ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1340.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1340.zip) |
| `1347` | `1347_ホウオウ` | ホウオウ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1347.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1347.zip) |
| `1349` | `1349_カノン` | カノン | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1349.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1349.zip) |
| `1355` | `1355_アイラ` | アイラ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1355.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1355.zip) |
| `1356` | `1356_シナツ` | シナツ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1356.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1356.zip) |
| `1358` | `1358_ユキノ` | ユキノ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1358.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1358.zip) |
| `1359` | `1359_サツキ` | サツキ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1359.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1359.zip) |
| `1360` | `1360_アラクネ` | アラクネ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1360.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1360.zip) |
| `1361` | `1361_サクラ` | サクラ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1361.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1361.zip) |
| `1362` | `1362_ナーナ` | ナーナ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1362.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1362.zip) |
| `1369` | `1369_ルルィ` | ルルィ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1369.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1369.zip) |
| `1392` | `1392_ミホ` | ミホ | - | joy, normal, sad, surprised | 230 MB | [下载 `prcn_1392.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1392.zip) |
| `1394` | `1394_エリカ` | エリカ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_1394.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_1394.zip) |
| `9001` | `9001_モーラ` | モーラ | 莫拉 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9001.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9001.zip) |
| `9002` | `9002_フレイヤ` | フレイヤ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9002.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9002.zip) |
| `9003` | `9003_カリザ` | カリザ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9003.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9003.zip) |
| `9004` | `9004_オクトー` | オクトー | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9004.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9004.zip) |
| `9005` | `9005_ティア` | ティア | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9005.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9005.zip) |
| `9006` | `9006_ぷうきち` | ぷうきち | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9006.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9006.zip) |
| `9007` | `9007_リーザ` | リーザ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9007.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9007.zip) |
| `9008` | `9008_ドクロ親父` | ドクロ親父 | - | normal | 230 MB | [下载 `prcn_9008.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9008.zip) |
| `9009` | `9009_ミロク` | ミロク | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9009.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9009.zip) |
| `9010` | `9010_ゼーン` | ゼーン | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9010.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9010.zip) |
| `9011` | `9011_アゾールド` | アゾールド | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9011.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9011.zip) |
| `9012` | `9012_ノウェム` | ノウェム | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9012.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9012.zip) |
| `9013` | `9013_ヴォルガーノ` | ヴォルガーノ | 沃尔加诺 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9013.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9013.zip) |
| `9014` | `9014_ヤトガミ` | ヤトガミ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9014.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9014.zip) |
| `9015` | `9015_ミーア` | ミーア | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9015.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9015.zip) |
| `9016` | `9016_幻境竜后` | 幻境竜后 | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9016.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9016.zip) |
| `9017` | `9017_カズマサ` | カズマサ | 和正 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9017.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9017.zip) |
| `9018` | `9018_マリア` | マリア | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9018.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9018.zip) |
| `9019` | `9019_グルーヌイ` | グルーヌイ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9019.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9019.zip) |
| `9020` | `9020_アルシャト` | アルシャト | - | joy, normal, sad, surprised | 230 MB | [下载 `prcn_9020.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9020.zip) |
| `9021` | `9021_ロランド` | ロランド | - | anger, normal, sad, surprised | 231 MB | [下载 `prcn_9021.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9021.zip) |
| `9022` | `9022_ゴウシン` | ゴウシン | 豪神 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9022.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9022.zip) |
| `9023` | `9023_ポポじいさん` | ポポじいさん | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9023.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9023.zip) |
| `9024` | `9024_ミネルヴァ` | ミネルヴァ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9024.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9024.zip) |
| `9025` | `9025_ラフィ` | ラフィ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9025.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9025.zip) |
| `9026` | `9026_メリッサ` | メリッサ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9026.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9026.zip) |
| `9027` | `9027_ジャック` | ジャック | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9027.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9027.zip) |
| `9028` | `9028_マサキ` | マサキ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9028.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9028.zip) |
| `9029` | `9029_スバル` | スバル | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9029.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9029.zip) |
| `9030` | `9030_カガミ` | カガミ | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9030.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9030.zip) |
| `9101` | `9101_男性` | 男性 | 男性路人 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9101.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9101.zip) |
| `9102` | `9102_女性` | 女性 | 女性路人 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9102.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9102.zip) |
| `9103` | `9103_女の子` | 女の子 | 女孩 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9103.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9103.zip) |
| `9104` | `9104_男の子` | 男の子 | 男孩 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9104.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9104.zip) |
| `9105` | `9105_店主` | 店主 | 店主 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9105.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9105.zip) |
| `9106` | `9106_店員` | 店員 | 店员 | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9106.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9106.zip) |
| `9107` | `9107_店長` | 店長 | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9107.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9107.zip) |
| `9108` | `9108_少年` | 少年 | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9108.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9108.zip) |
| `9109` | `9109_少女` | 少女 | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9109.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9109.zip) |
| `9110` | `9110_貴族` | 貴族 | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9110.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9110.zip) |
| `9111` | `9111_老人` | 老人 | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9111.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9111.zip) |
| `9112` | `9112_おばあさん` | おばあさん | - | anger, joy, normal, sad, surprised | 231 MB | [下载 `prcn_9112.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9112.zip) |
| `9113` | `9113_兵士` | 兵士 | 王宫士兵 | normal | 230 MB | [下载 `prcn_9113.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_9113.zip) |
| `monika` | `monika` | monika | 莫妮卡（扩展情绪版） | anger_explode, cafe_service, normal_officer, restraint_gununu, sweets_joy | 232 MB | [下载 `prcn_monika.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_monika.zip) |
| `ninon` | `ninon` | ninon | 妮侬（扩展情绪版） | denchu_panic, joy_desu, normal_bushido, spicy_bitter_panic | 231 MB | [下载 `prcn_ninon.zip`](https://github.com/MonicaRRR/prcn-all-gpt-sovits-tts/releases/download/weights-v1/prcn_ninon.zip) |

</details>

---

## 🛠️ 常见问题（FAQ）

1. **只想要某几个角色，不想下载几十 GB？**
   使用 `python3 scripts/download_models.py --only 0001 1053 1059`，或者直接点击上方表格的「直链下载」解压到本仓库根目录即可。
2. **Mac Apple Silicon（M1/M2/M3/M4）报错 MPS 算子不支持？**
   启动服务前设置 `export PYTORCH_ENABLE_MPS_FALLBACK=1`（`server/tts_server.py` 已内置自动设置）。
3. **PyTorch 2.6+ 加载 `.ckpt`/`.pth` 报错 `weights_only`？**
   `server/tts_server.py` 已内置 `TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD=1`，开箱即用。
4. **如何从 Google Colab 增量补充新训练的角色？**
   使用 [`scripts/upload_from_colab.py`](scripts/upload_from_colab.py)，支持多线程并发打包并自动跳过已上传角色。

---

## ⚖️ 免责声明

本仓库所有模型权重与参考音频仅供个人学习、同人二创与非商业技术研究使用，**严禁用于任何商业用途、冒充他人或违法违规场景**。游戏角色与原声版权均归 Cygames 及相关声优/版权方所有。
