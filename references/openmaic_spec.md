# OpenMAIC 技术规格

「已实测」= 2026-12-03 在 open.maic.chat 实际验证过（含把本仓库示例包导入平台的实测）。「未验证」= 推断，执行时要自己确认。
第 0 步核对到仓库最新代码与本文不一致时，以最新代码为准。

## 1. 课堂包结构

```
课程名.maic.zip            （不压缩存储）
├── manifest.json
└── audio/                留白静音、练习计时静音、可选的本地预生成配音
```

导入入口：OpenMAIC →「我的课程」→「导入课堂」（只接受 .zip）。已实测：约 2 MB 的自制包可以导入；第一次导入超时过一次，重试成功。

**自制包里的音频会被完整保留（2026-12-03 open.maic.chat 已实测）**：`audio/*.mp3` 在 `mediaIndex` 里登记、不带 `sourceRef`，导入后平台原样保留并播放，包括 15 秒静音留白。所以留白用静音音频、配音用本地预生成 MP3 都是可靠做法。

### manifest.json

```json
{
  "formatVersion": 1,
  "exportedAt": "2026-12-03T04:41:40.181Z",
  "appVersion": "0.0.0",
  "stage": {
    "name": "课程名", "description": "一句话简介",
    "language": "面向××，全程使用简体中文口语化讲解。",
    "style": "professional", "videoManifest": {},
    "createdAt": 1794313980838, "updatedAt": 1794315239501
  },
  "agents": [{
    "name": "老师名", "role": "teacher", "persona": "人设",
    "avatar": "/avatars/teacher-2.png", "color": "#3b82f6", "priority": 10,
    "voiceConfig": {"voiceId": "aiden", "providerId": "cogevol_maas_tts"},
    "voiceDesign": {"gender": "male", "texture": "沉稳", "delivery": "从容", "identity": "中文男讲师"}
  }],
  "scenes": [{
    "type": "interactive", "title": "S01｜幕标题", "order": 1,
    "content": {
      "url": "", "html": "<!DOCTYPE html>…整幕的自包含网页…",
      "type": "interactive", "widgetType": "game",
      "widgetConfig": {"type": "game", "sceneId": "S01", "speakers": [0, 1, 0]}
    },
    "actions": [
      {"id": "action_Ab3dE6gH", "type": "widget_setState", "state": {"line": 0}},
      {"id": "action_Zx9cV7bN", "type": "speech", "text": "第一句台词"}
    ]
  }],
  "mediaIndex": {"audio/think-S01-3.mp3": {"type": "audio", "format": "mp3", "mimeType": "audio/mpeg"}}
}
```

- 每一幕都是 `interactive` 场景，画面是 `content.html` 里的一张自包含网页，平台把它放进一个会缩放的 iframe。
- `role`：`teacher` / `assistant` / `student`。已知头像：`/avatars/teacher-2.png`、`/avatars/assist.png`、`/avatars/curious.png`。
- `widgetType` 用 `"game"`（已实测可导入；其他取值未验证）。
- 动作 `id`：`action_` + 8 位字母数字，全课唯一。
- 说话人序号数组 `speakers` 写两份：幕页面的 `scene-data` 里一份（配音脚本优先读），`widgetConfig` 里一份（备用）。导入是否会过滤 `widgetConfig` 的自定义字段未验证，所以以 `scene-data` 为准。
- 平台导出的包里 `mediaIndex` 每项还有 `sourceRef`（平台资源 id）。自制包没有它，**不影响导入：不带 `sourceRef` 的音频导入后完整保留（2026-12-03 open.maic.chat 已实测）**。
- 平台内部文档模型（已实测）：导入后语音动作的音频字段是 `audioId: "ast_…"`。

## 2. course.json

```json
{
  "title": "课程名", "audience": "对象", "minutes": 45,
  "mode": "auto",
  "thinkSec": 15,
  "description": "一句话简介",
  "colorSystem": {
    "concept":    {"color": "#0EA5E9", "label": "概念"},
    "case":       {"color": "#F59E0B", "label": "案例"},
    "pitfall":    {"color": "#EF4444", "label": "误区"},
    "practice":   {"color": "#10B981", "label": "练习"},
    "conclusion": {"color": "#8B5CF6", "label": "结论"},
    "think":      {"color": "#0EA5E9", "label": "思考"}
  },
  "agents": [
    {"name": "老师名", "role": "teacher", "color": "#3b82f6", "voice": "aiden", "persona": "人设"},
    {"name": "学生名", "role": "student", "color": "#f59e0b", "voice": "vivian", "persona": "人设"}
  ],
  "scenes": [{
    "id": "S01", "title": "幕标题", "type": "interactive",
    "objective": "这一幕学完能做到什么",
    "lines": [{
      "n": 1, "agentIndex": 0, "text": "台词",
      "think": "（可选）这句之前的思考题",
      "practice": {"prompt": "（可选）这句之后的练习要求", "sec": 60},
      "cues": [
        {"r": 0,    "t": "cam",  "v": [1.5, 27, 52]},
        {"r": 0, "t": "stk",  "pos": "lt", "kind": "case", "text": "贴纸文字"},
        {"r": 0, "t": "cls",  "sel": "#box", "add": "open"},
        {"r": 0, "t": "w",    "v": {"years": 30}},
        {"r": 0, "t": "pin",  "text": "这一幕的结论句"}
      ]
    }]
  }]
}
```

- `mode`：`"auto"`（全程自动播放，不得有 `practice`）或 `"practice"`（至少一处 `practice`）。
- `n`：台词的全课连续编号，从 1 开始。
- `text`：只写要读出来的话。不要有 Markdown 符号、括号里的舞台提示。**一个视觉节拍为一拍**：有新内容要上屏、高亮或状态变化的地方必须拆拍；同一角色连说两句且第二句没有新的画面动作时合并成一拍。单拍建议 ≤ 80 字（> 100 字打包器警告）。不写 ①②③、`1.`、`+ / % # ° → =` 等符号，不写数字比例（`1:500`）、数字区间连字符（`2025-2026`）、5 位以上阿拉伯数字（`100000`），一律改成汉字说法；英文缩写和多音字打包器会列出来供复核。
- 节奏：平台中文 TTS 实测约 **270 字 / 分钟**。预估时长 = 台词总字数 ÷ 270 + 留白 + 练习 + 0.3 秒 × widget 动作数（每拍 1 个，每处留白 / 练习再加 1 个）。带 `--audio` 且配音齐全时，打包器另外报告按真实音频算出的实测时长。
- `cues`：`r` 是该动作在这句台词中的位置（0–1），按从小到大排列。**上屏动作一律写 `r: 0`**（这句话开始时出现）；要在句中出现就把句子拆成两拍。`r > 0.3` 的上屏动作打包器会警告。类型：

| t | 作用 | 字段 |
| :-- | :-- | :-- |
| `cam` | 镜头推拉摇移（作用于 `.cam` 元素） | `v: [倍数, 焦点x%, 焦点y%]`，可加 `clear: 1` 清掉已有贴纸（保留 `pin`）。只在内容确实换了位置时用，不要为了让画面动而用 |
| `stk` | 弹出贴纸 / 气泡 / 数值牌（放进 `.stickers` 层）。**会一直留着**，直到同一 `pos` 来了新贴纸、被 `clr` 清掉、或本幕结束 | `pos`: `tc` `lt` `lb` `rt` `rb` `bb` `c`；`kind`: `colorSystem` 的键；`text` |
| `pin` | 把结论句钉在屏幕下方的通栏；新的 `pin` 替换旧的 | `text`，可选 `kind`（默认 `conclusion`） |
| `clr` | 清掉贴纸（默认保留 `pin`） | 可选 `pos`（只清这个位置）、`all: 1`（连 `pin` 一起清） |

版面预留：贴纸 `lt` `tc` `rt` 占 `.stickers` 层顶部约 60px，`pin` 占底部约 65px 通栏。页面自己的文字、坐标轴标签、图例不要放进这两条带子里，否则 `beat_review.py` 会报「② 遮挡」。
| `cls` | 给元素加减 class，触发 CSS 动画（开盒、高亮某段） | `sel`、`add`、`remove` |
| `w` | 状态补丁，交给 `SceneHooks.set()`（曲线生长、滑块移动） | `v: {…}` |
| `pill` | 高亮底部第几个关键词胶囊 | `v: 序号` |

## 3. 幕页面

从 `assets/scene_template.html` 起步，每幕一个 `scenes_src/Sxx.html`。打包器会注入两处占位符：`/*__SCENE_DATA__*/`（本幕数据）和 `/*__RUNTIME__*/`（`assets/scene_runtime.js` 原文），并把 `__IMG:文件名__` 换成 `images/` 里对应图片的 base64。

要求：

- 根元素 `<div id="stage">`，按 1000 × 562.5 的设计稿写；运行时负责等比缩放和居中。
- 完全自包含：不得有任何外链（脚本、样式、字体、图片）。不得使用 `speechSynthesis`。
- 底图不含文字；标题、气泡、数值牌用 HTML 文字或 `stk` 贴纸叠加（图文分层）。
- 图表和机关写成「状态驱动」：提供 `window.SceneHooks = { reset(), set(patch, instant) }`。自动演示（`w` 类 cue）和用户点击都调用 `set()`；`instant` 为真时不播过渡动画。
- 练习：学生做完后调用 `SceneRuntime.practiceDone()`。
- 给带 `transform` 属性的 SVG 元素加 CSS 动画会覆盖它的位置：定位放外层 `<g>`，动画放内层 `<g>`。
- 单张图片建议 ≤ 200 KB；单幕页面过大（> 1 MB）或 manifest 过大（> 6 MB）可能导入超时（经验值，上限未验证）。

注入后的 `scene-data` 字段：`id`、`title`、`thinkSec`、`secPerChar`、`colorSystem`、`agents`、`speakers`、`silentTexts`、`practices`、`lines`（含 `text` 和 `cues`）、`durs`。句内时间轴按该句时长推算：`durs[i]` 有值用它（真实音频时长），否则按 `text.length × 0.21` 秒估算。

## 4. 动作与画面同步（已实测）

平台按顺序执行 `actions`：

| 动作 | 作用 | 耗时 |
| :-- | :-- | :-- |
| `speech` | 播放这句的音频；没有音频时按约 0.15 秒 / 字计时（最少 2 秒） | 音频时长 |
| `widget_setState` | 向 iframe 发 `{type:"SET_WIDGET_STATE", state, content}` | 固定 0.3 秒 |
| `widget_highlight` | 发 `{type:"HIGHLIGHT_ELEMENT", target, content}` | 0.3 秒 |
| `widget_reveal` | 发 `{type:"REVEAL_ELEMENT", target, content}` | 0.3 秒 |
| `widget_annotation` | 发 `{type:"ANNOTATE_ELEMENT", target, content}` | 0.3 秒 |

本技能的约定（`scene_runtime.js` 已实现）：

- 每句台词前一个 `widget_setState`，`state` 为 `{"line": 句序号}`；幕页面收到后进入这一句并播放 cues。
- 收到下一句时，把上一句没播完的 cues 立即补完，状态不丢。
- 跳转到任意一句时，从头瞬间重建到该句之前的状态：`rebuild(li)` 从本幕第 0 句起把之前所有 cues **含 `stk`、`pin`、`clr`** 原样重放，所以跳转、重播、逐拍截图看到的累积内容和顺序播放一致。
- 思考 / 练习倒计时卡片出现时，底部的关键词胶囊和 `pin` 通栏暂时隐藏，卡片消失后恢复。
- 时长：每个 `widget_setState` 固定占 0.3 秒，拍数多时会累积（700 拍约 3.5 分钟），打包器的时长预估已计入。
- 已知限制：平台暂停时幕页面收不到通知，当前这一句的画面动画会自己走完；平台倍速播放时幕页面的时间轴不会同步加速。

## 5. 思考留白（15 秒）

按优先级选用：

1. **平台原生停顿动作**：第 0 步核对到最新版有原生的等待 / 停顿动作时，用它。（2026-12-03 时没有发现。）
2. **静音音频（标准方案，`--think-mode audio`，默认）——2026-12-03 open.maic.chat 已实测：自制包里的静音 MP3 导入后保留，留白按 15 秒停留**：1 个 `widget_setState {"think": 句序号}`（幕页面显示倒计时卡片）+ 1 条 `speech`，其 `text` 为 `（思考留白）`、`audioRef` 指向一段 15 秒静音 MP3。打包器自动生成静音文件（已实测可被浏览器解码，时长 14.99 秒）。编辑器时间轴上每次留白只有 2 条动作。
3. **空动作降级（`--think-mode ticks`）**：1 个 `think` + 49 个 `{"tick": k}` 空动作，每个 0.3 秒。时间轴会很长。**仅作极端兼容降级**：平台某次升级后不再保留自制音频时才用，平时不用。离线验收版在这种模式下同样不会提前显示下一句（不剧透），练习同样会等。

导入后顺带看一眼第一处留白是否停了约 15 秒即可（常规抽查，不必在交付说明里特别强调）。

注意：

- 留白那条 `speech` 的字幕会显示「（思考留白）」。
- **不要对含留白的幕使用编辑器的「重新生成全部配音」**，它会把「（思考留白）」读出来并覆盖静音。配音脚本 `tts_console.js` 会自动跳过留白和练习计时。
- 想要轻微滴答声：有 ffmpeg 等工具时可自行生成 15 秒滴答 MP3 替换同名静音文件；没有就用静音。

## 6. 动手练习与防翻页

写法：在某句台词上加 `practice: {prompt, sec}`。打包后的顺序是：这句台词 → `widget_setState {"practice": 句序号}`（幕页面显示练习卡片和倒计时，调用 `SceneHooks.practiceStart()`）→ 一条静音 `speech`（时长 = `sec`，作为练习时间窗）。

**线上（OpenMAIC）**：平台不会等学生操作完，时间窗结束就继续往下播，这一幕播完会自动进入下一幕。幕页面无法让平台暂停。所以要同时做到：

1. 练习放在一幕的**最后一句**（打包器强制检查），时间窗 `sec` 给足（按练习难度定，常用 30–120 秒）。揭晓答案和讲评放到下一幕。
2. 练习所在的那句台词明确说「请先点暂停，做完再继续」（没有「暂停」二字打包器会警告）；练习卡片上也写着「建议先点暂停」。
3. 学生做完后卡片显示「练习完成，点下一步继续」；提前做完可以手动点下一幕。
4. 交付说明里告诉用户：播放栏有「Auto-play」开关，关掉后是否会在每幕结束时停下**未验证**，请用户试一次。
5. 第 0 步核对：平台介绍里说测验场景「会等你」。如果最新版的原生测验场景能等待作答、且练习是选择题型，可以改用原生测验场景（其包格式本文未覆盖，需按最新代码确认）。

**离线验收版**：真正会等。练习开始后停住，直到幕页面调用 `SceneRuntime.practiceDone()` 或用户点「跳过练习」。字幕条会提示线上将在多少秒后继续。两种留白模式下都一样。

离线验收版还会把暂停和倍速同步给幕页面（`OFFLINE_PAUSE`、`OFFLINE_SPEED`，平台不会发送这两种消息）：暂停、切页时幕页面停表，并把页面上所有 CSS 动画和过渡冻结在当前帧（`document.getAnimations()`），恢复时按倍速继续。所以离线暂停时画面会冻结；线上暂停时当前句的画面仍会走完，这是离线和线上唯一的行为差别。

## 7. 配音：三层方案

平台现状（已实测）：讲解配音只用讲师一个音色，编辑器里不能逐句选音色。要「老师、学生不同音色」，按下面的顺序选用。**在平台还没有原生多角色配音的情况下，第 2 层是主力推荐方案**；第 3 层只在没有本地 TTS 环境时作线上兜底。

**第 1 层：平台原生多角色**。第 0 步核对到最新版支持逐句指定说话人或音色时，用原生功能。（2026-12-03 时没有。）

**第 2 层（主力推荐）：本地预生成多角色 MP3，随包导入**——2026-12-03 open.maic.chat 已实测：自制包里的 `audio/*.mp3` 导入后完整保留。好处：音色、读音可以在导入前逐句听过并重配；画面时间轴用的是真实时长；不占平台额度；改课后重新打包不用在平台上重配。（实测用的是示例包里的静音 MP3；带人声的 MP3 走同一条 `audio/*.mp3` + `mediaIndex` 通道，首次使用时导入后抽听两三句确认。）你有可用的 TTS 能力时：每句台词按说话人用不同音色生成 `audio/audio-<n>.mp3`（`n` 是台词全课序号），打包时加 `--audio audio`。打包器会登记 `audioRef` 和 `mediaIndex`，并把真实时长写进各幕的 `durs`。导入后抽查是否有声（自制包音频能否导入：未验证）；无声就改用第 3 层。

**第 3 层（线上兜底，仅在没有本地 TTS 环境时用）：`scripts/tts_console.js`**。导入后，用户在课堂页面打开浏览器 Console，粘贴整段脚本运行。它逐句调用平台语音接口并指定音色，把音频挂回每句，再把真实时长写回幕页面。

- 音色从课堂角色配置（每个角色的 `voiceConfig.voiceId`）读取，不写死；可用 `VOICE_OVERRIDE` 临时指定。
- 可断点续传：已有配音的句子跳过；`FORCE = true` 全部重配。
- 自动跳过留白和练习计时。
- 走的是平台内部接口，非公开功能，平台升级后可能失效；会消耗账号语音额度。失效时退回编辑器「重新生成全部配音」（单音色，且注意第 5 节的留白问题）。

已知音色（`cogevol_maas_tts`，中文）：`aiden`（男）、`ryan`（男）、`serena`（女）、`vivian`（女）。老师和学生各选一个不同的。

## 8. 交付说明模板（写给用户）

1. 导入：「我的课程」→「导入课堂」→ 选 zip；超时就重试；导入后拖进目标文件夹。
2. 导入后抽查：随便播一幕，确认画面随口播变化、留白处有倒计时卡片。
3. 配音：说明用的是第几层方案。第 2 层：包里已带分角色配音，导入即可播放。第 3 层：给出操作步骤和注意事项。
4. 配音后抽查：声音是否分角色、画面是否跟上、有没有读错字。
5. 练习模式：提醒学生先暂停再动手；试一下关闭 Auto-play 的效果。
6. 已知限制：暂停时当前句画面会走完；倍速时画面不加速。
7. 以后要改课：从平台重新导出，或改 `course.json` 后重新打包导入（平台上的配音需重做）。

## 9. 未验证事项汇总

已从本节移出并转为「已实测」的事项：自制包里不带 `sourceRef` 的音频（静音留白、本地预生成配音）导入后完整保留（2026-12-03，见第 1、5、7 节）。

仍未验证：

- `widgetConfig` 自定义字段导入后是否原样保留
- `widgetType` 除 `"game"` 外的取值
- 关闭 Auto-play 是否在每幕结束时停下
- 原生测验场景的包格式和等待行为
- 包大小上限
