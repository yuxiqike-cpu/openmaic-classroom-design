# Open MAIC课堂设计

一个给 AI 用的技能：从一个主题出发，按固定步骤设计一堂可视化、可交互、学完能落地的课堂，产出离线网页验收版和可直接导入 [OpenMAIC](https://github.com/THU-MAIC/OpenMAIC) 的 `.maic.zip`。

## 目录

```
openmaic-classroom-design/
├── SKILL.md                      主文件：分工与调用、工作流程（0–9 步）、设计原则、验收清单
├── references/
│   ├── openmaic_spec.md          课堂包格式、动作协议、留白 / 练习 / 配音规划
│   ├── platform_ops.md           上传（含两段式导入）、平台实测、平台内修改、平台自动配音
│   └── image_handoff.md          交给生图 AI 的交接包、自检与回执、主 AI 验收
├── scripts/
│   ├── pack_maic.py              生成幕页面 + 离线验收版 + 课堂包 + 配音规划表，并自检
│   ├── validate_maic.py          校验 .maic.zip
│   ├── beat_review.py            逐拍审片：对照表 + 逐拍 DOM 体检 + 去重关键帧 3×3 拼图
│   └── platform/                 在 OpenMAIC 页面里执行：两段式写回、逐页自动配音、平台体检
├── assets/
│   ├── scene_template.html       幕页面模板
│   ├── scene_runtime.js          幕页面运行时（打包时自动注入）
│   └── offline_shell.html        离线验收壳
└── examples/minimal/             三幕最小示例（14 拍）
```

`pack_maic.py`、`validate_maic.py` 只依赖 Python 3 标准库。`beat_review.py` 的 DOM 体检和截图需要 `playwright`（`pip install playwright && playwright install chromium`），关键帧去重建议装 `Pillow`；没有时可用 `--no-browser` 只出对照表。

## 子技能：数学改错课堂

`math-correction/` 是一个可以单独使用的子技能：给出孩子的数学作业或错题，做一堂逐题改错、每个知识点配同类新题、最后综合闯关的互动课。入口是 `math-correction/SKILL.md`，示例在 `math-correction/examples/line-angle/`。主技能判断到是数学改错课时会转到它。

## 试一下

```
python scripts/pack_maic.py examples/minimal/course.json --src examples/minimal/scenes_src --out dist
python scripts/validate_maic.py dist/复利是什么示例.maic.zip --scenes dist/scenes
python scripts/beat_review.py examples/minimal/course.json --dist dist --shots
```

然后双击 `dist/offline_classroom.html` 看离线验收版，打开 `dist/beat_review.html` 看关键帧审片页。

## 当前状态（2026-12-08，v3.2）

已在 open.maic.chat 实测（详见 `references/platform_ops.md`）：

- 配音由 OpenMAIC 自动生成，只有主讲一个音色。非主讲角色的台词自动加「名字说：」，主讲不加。
- 思考留白默认 10 秒：用一条文字为空格、挂静音 MP3 的台词实现。导入后保留，字幕显示空白，平台配音会跳过它。
- 能不能导入成功，看的是幕页面 HTML 的总量，不是 zip 有多大。HTML 太多时平台保存会超时或报 502，网页却只提示「无效文件」。打包器超过 150 KB 时自动生成两段式导入文件。
- 打包器会检查三类问题：结论条的字有没有读出来、有没有说半句话、邀请思考后有没有留白。

仍未验证的事项见 `references/openmaic_spec.md` 第 9 节。

## 给不同的 AI 用

技能本体就是 `SKILL.md` 加同目录的文件，任何能读文件、能运行 Python、能操作浏览器的 AI 都可以用：让它先读 `SKILL.md`，再按步骤执行。

- **Claude**：把整个文件夹作为技能添加（Claude Code 放到技能目录；Claude 应用里上传为技能）。
- **Codex、Gemini 等**：把仓库放进工作目录，在指令文件或对话里写明「按 `openmaic-classroom-design/SKILL.md` 执行」。

各工具的技能目录和指令文件位置会变，以各自当前的文档为准。

## 说明

- `references/openmaic_spec.md` 里标了哪些内容在 open.maic.chat 实测过、哪些未验证。
- 名字：技能显示名是「Open MAIC课堂设计」；`SKILL.md` 里的 `name` 和文件夹名用 `openmaic-classroom-design`（技能标识只能用小写字母、数字和连字符）。
- `scripts/platform/` 里的脚本调用的是平台网页自己使用的接口和按钮，平台升级后可能要调整；第 0 步核对时一并检查。
