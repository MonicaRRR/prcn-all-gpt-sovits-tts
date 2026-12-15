#!/usr/bin/env python3
"""Generate a comprehensive, easy-to-use README.md from models_index.json."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "MonicaRRR/prcn-all-gpt-sovits-tts"

# Helpful Chinese display names for major playable characters & NPCs
CN_NAMES: dict[str, str] = {
    "0001": "佑树 / 骑士君（主角）",
    "1001": "日和莉",
    "1002": "优衣",
    "1003": "怜",
    "1004": "未奏希",
    "1005": "茉莉",
    "1006": "茜里",
    "1007": "宫子",
    "1008": "雪",
    "1009": "杏奈",
    "1010": "真步",
    "1011": "璃乃",
    "1012": "初音",
    "1013": "七七香",
    "1014": "霞",
    "1015": "美里",
    "1016": "铃奈",
    "1017": "香织",
    "1018": "伊绪",
    "1020": "美美",
    "1021": "胡桃",
    "1022": "依里",
    "1023": "绫音",
    "1025": "铃莓",
    "1026": "铃",
    "1027": "惠理子",
    "1028": "咲恋",
    "1029": "望",
    "1030": "妮侬",
    "1031": "秋乃",
    "1032": "美冬",
    "1033": "栞",
    "1034": "优花梨",
    "1036": "镜华",
    "1037": "智",
    "1038": "栞",
    "1040": "碧",
    "1042": "千歌",
    "1043": "真琴",
    "1044": "伊莉亚",
    "1045": "空花",
    "1046": "珠希",
    "1047": "纯",
    "1048": "深月",
    "1049": "静流",
    "1050": "美咲",
    "1051": "纺希",
    "1052": "莉玛",
    "1053": "莫妮卡",
    "1054": "姬塔",
    "1055": "步未",
    "1056": "流夏",
    "1057": "吉塔",
    "1058": "佩可莉姆",
    "1059": "可可萝",
    "1060": "凯露",
    "1061": "矛依未",
    "1063": "亚里莎",
    "1071": "克莉丝提娜",
    "1111": "似似花",
    "9001": "莫拉",
    "9013": "沃尔加诺",
    "9017": "和正",
    "9022": "豪神",
    "9101": "男性路人",
    "9102": "女性路人",
    "9103": "女孩",
    "9104": "男孩",
    "9105": "店主",
    "9106": "店员",
    "9113": "王宫士兵",
    "monika": "莫妮卡（扩展情绪版）",
    "ninon": "妮侬（扩展情绪版）",
}


def render_readme(entries: list[dict]) -> str:
    total = len(entries)
    total_gb = sum(float(e.get("size_mb", 0)) for e in entries) / 1024.0

    rows = []
    for e in sorted(entries, key=lambda x: x["slug"]):
        slug = e["slug"]
        uid = slug.split("_")[0] if "_" in slug else slug
        jp_name = slug.split("_", 1)[1] if "_" in slug else slug
        cn = CN_NAMES.get(uid, "-")
        tag = e.get("release_tag", "weights-v1")
        asset = e["asset_name"]
        dl_url = f"https://github.com/{REPO}/releases/download/{tag}/{asset}"
        emos = ", ".join(e.get("emotions", [])) or "normal"
        size = f"{e.get('size_mb', 0):.0f} MB"
        rows.append(f"| `{uid}` | `{slug}` | {jp_name} | {cn} | {emos} | {size} | [下载 `{asset}`]({dl_url}) |")

    table_md = "\n".join(rows)

    return f"""# 👸 Princess Connect! Re:Dive — 全角色 GPT-SoVITS v2 语音合成模型库 & 本地 HTTP API

[![Public Repo](https://img.shields.io/badge/GitHub-Public-brightgreen)](https://github.com/{REPO})
[![Models](https://img.shields.io/badge/Trained%20Characters-{total}-blue)](https://github.com/{REPO}/releases/tag/weights-v1)
[![Framework](https://img.shields.io/badge/TTS-GPT--SoVITS%20v2-orange)](https://github.com/RVC-Boss/GPT-SoVITS)

收录《公主连结 Re:Dive》**{total} 个角色**（含主角骑士君/佑树、120 名可玩角色、莫拉及 40+ 剧情 NPC/路人声线，总权重体积约 **{total_gb:.1f} GB**）的 GPT-SoVITS v2 微调模型（GPT 12 epochs + SoVITS 8 epochs）、多情绪参考音频池，以及开箱即用的本地 FastAPI HTTP 语音合成服务。

> 💡 **托管说明**：所有 `.ckpt` / `.pth` 权重与参考音频均按角色打包为独立 `.zip` 托管在 [GitHub Releases (`weights-v1`)](https://github.com/{REPO}/releases/tag/weights-v1)（无 Git LFS 流量限额，支持单角色按需高速直链下载）。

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
git clone https://github.com/{REPO}.git
cd prcn-all-gpt-sovits-tts

# 1）查看全部可下载角色列表
python3 scripts/download_models.py --list

# 2）按需下载指定角色（支持 4 位 ID 或日文名，例如：佑树 0001、莫妮卡 1053、可可萝 1059、莫拉 9001）
python3 scripts/download_models.py --only 0001 1053 1059 9001

# 3）或者一键下载全部 {total} 个角色（约 {total_gb:.1f} GB，支持断点续下）
python3 scripts/download_models.py
```

### 第 3 步：启动本地 HTTP TTS 服务
```bash
python3 server/tts_server.py \\
  --gsv-dir /path/to/GPT-SoVITS \\
  --models-dir . \\
  --host 127.0.0.1 \\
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
curl -X POST http://127.0.0.1:9880/tts \\
  -H "Content-Type: application/json" \\
  -d '{{
    "character": "骑士君",
    "text": "モニカ、大丈夫？僕がそばにいるから、もう一人じゃないよ。",
    "text_lang": "ja",
    "emotion": "normal",
    "speed": 1.0,
    "format": "wav"
  }}' \\
  --output yuuki.wav

# 莫妮卡中文跨语种合成
curl -X POST http://127.0.0.1:9880/tts \\
  -H "Content-Type: application/json" \\
  -d '{{
    "character": "1053_モニカ",
    "text": "阁下，今天的巡逻任务也请多多指教！",
    "text_lang": "zh",
    "emotion": "joy",
    "format": "mp3"
  }}' \\
  --output monika.mp3
```

### Python 调用示例
```python
import requests

resp = requests.post(
    "http://127.0.0.1:9880/tts",
    json={{
        "character": "yuuki",       # 支持 "骑士君" / "佑树" / "0001" / "1053_モニカ" 等
        "text": "莫妮卡，别怕，我一直都在你身边。",
        "text_lang": "zh",
        "emotion": "normal",
        "speed": 1.0,
        "format": "mp3",
    }},
    timeout=120,
)
resp.raise_for_status()
with open("yuuki.mp3", "wb") as f:
    f.write(resp.content)
```
更多示例见 [`server/client_example.py`](server/client_example.py)；试听样本见 [`samples/`](samples/)。

---

## 📦 全部已发布角色列表（共 {total} 个）

<details open>
<summary><b>点击展开 / 收起全部 {total} 个角色直链下载表</b></summary>

| ID | Slug | 日文名 | 中文名/备注 | 支持情绪 | 体积 | 直链下载 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
{table_md}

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
"""


def main() -> int:
    idx_path = ROOT / "models_index.json"
    entries = json.loads(idx_path.read_text(encoding="utf-8")).get("characters", [])
    readme = render_readme(entries)
    (ROOT / "README.md").write_text(readme, encoding="utf-8")
    print(f"Generated README.md with {len(entries)} characters.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
