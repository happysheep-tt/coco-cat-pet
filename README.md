# Coco — a tuxedo cat for petdex 🐈‍⬛

> A cozy black-and-white tuxedo cat desktop mascot, built for [petdex](https://github.com/crafter-station/petdex).
> Modeled after a real cat named **Coco**.
>
> 一只黑白奶牛猫(tuxedo cat)桌面浮窗桌宠,原型是我家真实的猫 **Coco**。petdex 官方库里还没有奶牛猫,所以做了一只开源出来。

![spritesheet](pet/spritesheet.png)

| 真实的 Coco | 卡通形象 |
| :---: | :---: |
| <img src="reference/coco-real.jpg" width="220"> | <img src="source/base.jpeg" width="220"> |

## 这是什么 / What is this

[petdex](https://github.com/crafter-station/petdex) 是一个 macOS 桌面浮窗桌宠工具,会根据你在 Claude Code / Codex 里的状态(提问、运行工具、完成等)切换动画。每只宠物 = `pet.json` + `spritesheet.png`(8 列 × 9 行 = 72 帧,每帧 192×208)。

这个仓库就是奶牛猫 Coco 的完整素材:成品精灵图、生成用的原图、以及把原图加工成精灵图的全部脚本。

## 目录结构 / Layout

```
pet/                  # 成品,可直接用
  pet.json            #   元数据(名字、网格、动画定义)
  spritesheet.png     #   8×9 精灵图,1536×1872
source/               # Gemini(Nano Banana 图生图)生成的白底原图
  base.jpeg           #   坐姿基础形象(清醒/默认)
  sleep.jpeg          #   睡觉
  hurray.jpeg         #   庆祝
  walk-jump-work.jpeg #   走/跳/敲键盘 三合一
  review.jpeg sad.jpeg wait.jpeg   # 看资料 / 难过 / 好奇等待
scripts/              # 把原图加工成精灵图的 Python 脚本(Pillow + numpy)
  process_poses.py    #   裁切 + 抠白底 + 取最大连通块去标签/彩屑
  build_full_sheet_v3.py  # 最终版:拼成 8×9 精灵图(见下方姿态映射)
  ...                 #   其余为历史版本
reference/
  coco-real.jpg       # Coco 本喵的照片(生成形象的参考)
```

## 9 种姿态 → 精灵图行映射

`build_full_sheet_v3.py` 的最终映射(对应 petdex 桌面 App 的状态):

| 行 | petdex 状态 | Coco 在做什么 |
| :-: | :-- | :-- |
| 0 | idle | 坐姿基础形象(默认 / 思考 / 发呆) |
| 1 | running-right | 敲键盘工作(工具执行) |
| 2 | running-left | 敲键盘工作(镜像) |
| 3 | waving | 庆祝 🎉 |
| 4 | jumping | 跳(你发了消息) |
| 5 | failed | 难过(出错) |
| 6 | waiting | 好奇等待(需要你输入) |
| 7 | running | 基础形象(填充行) |
| 8 | review | 看资料(读取文件) |

## 怎么做出来的 / Pipeline

1. **画形象**:用 Gemini(Nano Banana 图生图)按真实照片生成白底的各种姿态图,放进 `source/`。
2. **抠图裁切**:`scripts/process_poses.py` 用洪水填充抠掉白底,再用最大连通块算法去掉图里的标签文字和彩屑。
3. **拼精灵图**:`scripts/build_full_sheet_v3.py` 给每个姿态加上呼吸 / 跳跃 / 打字等逐帧微动画,拼成 1536×1872 的 8×9 精灵图。

复现需要 Python 加 `pillow` 和 `numpy`:

```bash
pip install pillow numpy
python scripts/process_poses.py
python scripts/build_full_sheet_v3.py
```

## 怎么用 / Usage

把 `pet/` 里的两个文件放到 petdex 的宠物目录(例如 `~/.petdex/pets/coco/`)即可。或者用 petdex 的提交流程贡献到官方库:

```bash
npx petdex submit ./pet/
```

## License

形象与代码以 [MIT](LICENSE) 开源,欢迎自取自改。真实照片 `reference/coco-real.jpg` 版权归原主所有。
