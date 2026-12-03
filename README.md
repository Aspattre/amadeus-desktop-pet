# Amadeus 桌宠

一个基于 **Python + PySide6** 的透明桌面宠物：无边框、置顶、帧动画驱动，支持点击、拖拽、投喂、对话等互动。

![demo](https://img.shields.io/badge/platform-Windows%2010%2F11-blue) ![python](https://img.shields.io/badge/python-3.10%2B-3776AB)

## 下载

前往 **[Releases](https://github.com/Aspattre/amadeus-desktop-pet/releases/latest)** 下载：

| 文件 | 说明 |
|---|---|
| `Amadeus-standalone-win.zip` | **独立版**，解压到任意目录，双击 `启动.vbs` 运行（无控制台窗口），不需要安装 Python |
| `DSH-petpack.zip` | **DSH 插件改造素材包**：生成脚本 + 姿势素材 + 动作清单，需要先安装原版 `dsh-dafeiyu` 插件 |

> Windows 10 / 11 x64。首次运行如果 SmartScreen 拦截，点「更多信息 → 仍要运行」。

## 功能

- 透明无边框、始终置顶，可拖动
- 帧动画播放（manifest 驱动，帧速可调）
- 空闲随机小动作，带节奏控制
- 单击：上半身「摸头」/ 下半身「被戳」
- 双击：随机表演一个大动作
- 拖拽：被拎起来晃动；拖到屏幕顶部松手会「抓不住」掉下来
- 鼠标靠近会扭头看你
- 长时间不理会，自己睡着
- 拖动文件到她身上 = 投喂；喂多了会吃撑
- 右键菜单：跟她说话 / 投喂 / 催眠 / 晚安 / 置顶 / 退出
- 气泡对话框，台词可自定义（带颜文字）
- 22:00 后会催你睡觉

## 自己编译

```bash
pip install PySide6
python pet_app.py
```

打包成 exe：

```bash
pip install pyinstaller
pyinstaller --noconfirm --onedir --console --name Amadeus \
  --add-data "assets;assets" pet_app.py
```

产物在 `dist/Amadeus/`，整个文件夹一起分发。

## 素材说明

本仓库**不包含美术素材**。程序从 `assets/pet-manifest.json` 读取动作表，从 `assets/<clip>/*.webp` 读取帧图。

素材格式与动作命名约定见 [`assets/README.md`](assets/README.md)。

## 声明

本项目为**非商业同人作品**，角色形象版权归原权利方（Nitroplus / MAGES.）所有，
本项目**未获得授权**，仅供学习与个人娱乐，不收取任何费用。

权利方如认为本项目侵犯权益，请通过 Issue 联系，**承诺 72 小时内删除资源或下架仓库**。
详见 [NOTICE.md](NOTICE.md)。

代码部分以 MIT 协议开源，素材不在授权范围内。
