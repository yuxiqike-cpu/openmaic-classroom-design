# Open MAIC课堂设计

一个给 AI 用的技能：从一个主题出发，按固定步骤设计一堂可视化、可交互、学完能落地的课堂，产出离线网页验收版和可直接导入 [OpenMAIC](https://github.com/THU-MAIC/OpenMAIC) 的 `.maic.zip`。

## 目录

```
openmaic-classroom-design/
├── SKILL.md                      主文件：工作流程、设计原则、验收清单
├── references/openmaic_spec.md   课堂包格式、动作协议、留白 / 练习 / 配音方案
├── scripts/
│   ├── pack_maic.py              生成幕页面 + 离线验收版 + 课堂包，并自检
│   ├── validate_maic.py          校验 .maic.zip
│   ├── beat_review.py            逐拍审片：对照表 + 逐拍 DOM 体检 + 去重关键帧 3×3 拼图
│   └── tts_console.js            多角色配音控制台脚本（无本地 TTS 时的线上兜底）
├── assets/
│   ├── scene_template.html       幕页面模板
│   ├── scene_runtime.js          幕页面运行时（打包时自动注入）
│   └── offline_shell.html        离线验收壳
└── examples/minimal/             三幕最小示例（14 拍）
```

`pack_maic.py`、`validate_maic.py` 只依赖 Python 3 标准库。`beat_review.py` 的 DOM 体检和截图需要 `playwright`（`pip install playwright && playwright install chromium`），关键帧去重建议装 `Pillow`；没有时可用 `--no-browser` 只出对照表。

## 试一下

```
python scripts/pack_maic.py examples/minimal/course.json --src examples/minimal/scenes_src --out dist
python scripts/validate_maic.py dist/复利是什么示例.maic.zip --scenes dist/scenes
python scripts/beat_review.py examples/minimal/course.json --dist dist --shots
```

然后双击 `dist/offline_classroom.html` 看离线验收版，打开 `dist/beat_review.html` 看关键帧审片页。

## 当前状态（2026-12-03，v3.1）

已在 open.maic.chat 实测：

- 自制 `.maic.zip` 可导入；`audio/*.mp3`（不带 `sourceRef`，含 15 秒静音留白）**导入后完整保留**。
- 因此思考留白的标准方案是静音音频（`--think-mode audio`，默认）；`ticks` 只作极端兼容降级。
- 平台讲解配音只有讲师一个音色。多角色配音的**主力方案是本地预生成 MP3 + `--audio` 随包导入**（打包器写入真实时长）；`tts_console.js` 是没有本地 TTS 环境时的线上兜底。

仍未验证的事项见 `references/openmaic_spec.md` 第 9 节。

## 给不同的 AI 用

技能本体就是 `SKILL.md` 加同目录的文件，任何能读文件、能运行 Python 的 AI 都可以用：让它先读 `SKILL.md`，再按步骤执行。

- **Claude**：把整个文件夹作为技能添加（Claude Code 放到技能目录；Claude 应用里上传为技能）。
- **Codex、Gemini 等**：把仓库放进工作目录，在指令文件或对话里写明「按 `openmaic-classroom-design/SKILL.md` 执行」。

各工具的技能目录和指令文件位置会变，以各自当前的文档为准。

## 说明

- `references/openmaic_spec.md` 里标了哪些内容在 open.maic.chat 实测过、哪些未验证。
- 名字：技能显示名是「Open MAIC课堂设计」；`SKILL.md` 里的 `name` 和文件夹名用 `openmaic-classroom-design`（技能标识只能用小写字母、数字和连字符）。
- `tts_console.js` 使用平台内部接口，平台升级后可能失效。
