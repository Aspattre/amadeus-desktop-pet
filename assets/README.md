# assets/

放你自己的角色素材，本目录默认不进 Git（见 `.gitignore`）。

## 目录结构

```
assets/
├─ pet-manifest.json
├─ idle/idle_001.webp ...
├─ blink/blink_001.webp ...
└─ ...
```

## pet-manifest.json 最小结构

```json
{
  "formatVersion": 1,
  "characterId": "my-character",
  "baseSize": 412,
  "maxFrameWidth": 412,
  "maxFrameHeight": 344,
  "clips": {
    "idle":     { "frames": ["idle/idle_001.webp"], "frameMs": 55, "loop": true },
    "head_pat": { "frames": ["head_pat/head_pat_001.webp"], "frameMs": 45, "loop": false }
  },
  "stateMap": {},
  "idleMicroClips": ["blink"],
  "idleMicroIntervalsMs": { "normal": [2600, 6200] }
}
```

- 画布固定 `baseSize × maxFrameHeight`，帧图透明背景
- `frameMs` 越大越慢（42 ≈ 24fps，55 ≈ 18fps）
- `loop: true` 循环播放，否则播完回 idle

## 动作命名约定

引擎按名字调用，缺失会自动跳过：

| 名字 | 触发 |
|---|---|
| `idle` | 待机循环 |
| `head_pat` | 点上半身 |
| `poke` | 点下半身 |
| `dragging` / `dragging_release` | 拖拽中 / 松手落地 |
| `sleep` / `doze` / `wakeup` | 睡着 / 打瞌睡 / 被叫醒 |
| `drink` | 投喂 |
| `nod` / `wave` | 通用回应 / 打招呼 |
| `big_stretch` / `yawn` | 双击表演 |

`idleMicroClips` 列出的名字会作为空闲随机动作。

> 建议先只做 `idle` + `head_pat` 两个动作跑通，再逐步增加。
