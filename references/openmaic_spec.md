# OpenMAIC 技术规格

「已实测」= 在 open.maic.chat 实际验证过，标了日期（2026-12-03 或 2026-12-08）。「未验证」= 推断，执行时要自己确认。
上传、平台实测、平台内修改、平台配音的操作步骤见 `references/platform_ops.md`；交给生图 AI 的说明见 `references/image_handoff.md`。
第 0 步核对到仓库最新代码与本文不一致时，以最新代码为准。

## 1. 课堂包结构

```
课程名.maic.zip
├── manifest.json
└── audio/                留白和练习计时用的静音 MP3（同样时长共用一个文件），可选的本地预生成配音
```

导入入口：OpenMAIC →「我的课程」→「导入课堂」（只接受 .zip）。

**导入能不能成功，看的是幕页面 HTML 的总量，不是 zip 有多大**（2026-12-08 实测，详见 `platform_ops.md` 第 1 节）：
- 平台把整门课一次性存到服务器，HTML 越多越慢，而且波动很大。
- HTML 总量 330 KB 以上时多次返回 502；150 KB 以内稳定。
- 网页对任何失败都只报「无效文件，请选择有效的 .maic.zip 文件。」，而且服务器有时在网页报错后仍会存好，直接重传会出现重复课程。
- 打包器会报告 HTML 总量。超过 150 KB 时自动生成两段式导入文件。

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
      {"id": "action_Zx9cV7bN", "type": "speech", "text": "第一句台词"},
      {"id": "action_Qw2eR4tY", "type": "speech", "text": " ", "audioRef": "audio/think-10s.mp3"}
    ]
  }],
  "mediaIndex": {"audio/think-10s.mp3": {"type": "audio", "format": "mp3", "mimeType": "audio/mpeg"}}
}
```

- 每一幕都是 `interactive` 场景，画面是 `content.html` 里的一张自包含网页，平台把它放进一个会缩放的 iframe。
- `role`：`teacher` / `assistant` / `student`。已知头像：`/avatars/teacher-2.png`、`/avatars/assist.png`、`/avatars/curious.png`。
- 平台配音只用主讲（`teacher`）的 `voiceConfig`。其他角色的 `voiceConfig` 只在「本地分角色配音」时有意义。
- `speech` 动作的 `voice` 字段：平台的格式里有，但平台配音时不读它（2026-12-08 读源码）。不要指望用它做多角色配音。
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
  "thinkSec": 10,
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
    {"name": "老师名", "role": "teacher", "lead": true, "color": "#3b82f6", "voice": "aiden", "persona": "人设"},
    {"name": "小陈", "role": "assistant", "color": "#10b981", "voice": "ryan", "persona": "助教，可选", "prefix": "（可选）配音时的前缀，默认「小陈说：」"},
    {"name": "学生名", "role": "student", "color": "#f59e0b", "voice": "vivian", "persona": "人设"}
  ],
  "scenes": [{
    "id": "S01", "title": "幕标题", "type": "interactive",
    "objective": "这一幕学完能做到什么",
    "lines": [{
      "n": 1, "agentIndex": 0, "text": "台词",
      "think": "（可选）这句之前的思考题：上一句说完后静音 thinkSec 秒，并显示思考卡",
      "pauseAfter": "（可选，true 或思考题）这句说完后静音 thinkSec 秒；邀请思考的句子必须有",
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
- `agents`：一位主讲（`lead: true`，没写时取第一位 `teacher`），可以再加助教、学生，建议总共不超过 3 位。平台配音时，非主讲角色的台词自动加「名字说：」前缀（`prefix` 可改写法），主讲不加。`text` 里不要自己写前缀，打包器会加。
- `thinkSec`：留白秒数，默认 10。
- 留白触发：台词里出现「想一想 / 先想 / 停下来 / 点暂停 / 猜一猜 / 你觉得呢」等邀请思考的说法时，这句必须带 `pauseAfter`，或下一句带 `think`，否则打包器报错。
- 结论：`pin` 结论条上的字必须在同一拍的口播里读出来（标点和阿拉伯数字可以不同），否则打包器报错。台词不能以冒号结尾（「这一页的结论是：」后面必须把结论读出来）。贴纸 `stk` 的字和口播重合不到一半时警告。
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
- 默认完全自包含：不得有外链（脚本、样式、字体、图片）。例外：用 `--runtime-url` 把运行时放到公开地址（2026-12-08 实测平台页面能加载外链脚本和样式），打包器只放行这一个地址。不得使用 `speechSynthesis`。
- 打包器会压缩每页 HTML（有 esbuild 就用 esbuild 压 CSS 和 JS；画面逐帧比对过没有变化）。
- 底图不含文字；标题、气泡、数值牌用 HTML 文字或 `stk` 贴纸叠加（图文分层）。
- 图表和机关写成「状态驱动」：提供 `window.SceneHooks = { reset(), set(patch, instant) }`。自动演示（`w` 类 cue）和用户点击都调用 `set()`；`instant` 为真时不播过渡动画。
- 练习：学生做完后调用 `SceneRuntime.practiceDone()`。
- 给带 `transform` 属性的 SVG 元素加 CSS 动画会覆盖它的位置：定位放外层 `<g>`，动画放内层 `<g>`。
- 单张图片建议 ≤ 200 KB。图片以 base64 写进页面，会直接增加 HTML 总量；图多的课优先用两段式导入。

注入后的 `scene-data` 字段：`id`、`title`、`thinkSec`、`secPerChar`、`leadIndex`、`dub`、`colorSystem`、`agents`、`speakers`、`silentTexts`、`practices`、`lines`（含实际配音的 `text`（已加前缀）和 `cues`）、`durs`。句内时间轴按该句时长推算：`durs[i]` 有值用它（真实音频时长），否则按 `text.length × 0.21` 秒估算。

## 4. 动作与画面同步（已实测）

平台按顺序执行 `actions`：

| 动作 | 作用 | 耗时 |
| :-- | :-- | :-- |
| `speech` | 播放这句的音频；没有音频时按约 0.15 秒 / 字计时（最少 2 秒）。文字为空格、挂静音 MP3 的 speech 播放静音，字幕显示为空白（2026-12-08 实测）。注意：浏览器只允许用户点击触发音频，用脚本点「播放」时静音会被跳过，测试留白要亲手点 | 音频时长 |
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

## 5. 思考留白（默认 10 秒）

**什么时候必须留白**：凡是台词请学生想一想、猜一猜、先暂停的地方，这句话说完必须真的停下来。只说「可以暂停想一想」却马上接着讲，等于没给时间。写法二选一：这句加 `pauseAfter`，或下一句加 `think`（思考题文字会显示在倒计时卡片上）。打包器检测到邀请思考的说法却没有留白时会报错。

**怎么实现（2026-12-08 实测）**：1 个 `widget_setState {"think": 句序号}`（幕页面显示倒计时卡片）+ 1 条 `speech`。这条 speech 的文字是**一个空格**，`audioRef` 指向静音 MP3（打包器自动生成，同样时长全课共用一个文件）。实测结果：

- 导入后静音音频保留，播放时按 10 秒停留。
- 字幕区显示为空白。文字是空字符串时，平台字幕会显示上一句的旧文字，所以用空格。
- 平台「重新生成全部配音」跳过这条，不会把留白读出来，也不会覆盖静音。
- v3.1 的写法是文字「（思考留白）」，平台配音会把这几个字读出来，已废弃，校验器会报错。

平台没有原生的「停顿」动作（2026-12-08 核对 `packages/@openmaic/dsl/src/action.ts`）。`--think-mode ticks`（用几十个 0.3 秒的空动作凑时间）只在平台不再保留自制音频时才用。

## 6. 动手练习与防翻页

写法：在某句台词上加 `practice: {prompt, sec}`。打包后的顺序是：这句台词 → `widget_setState {"practice": 句序号}`（幕页面显示练习卡片和倒计时，调用 `SceneHooks.practiceStart()`）→ 一条文字为空格的静音 `speech`（时长 = `sec`，作为练习时间窗）。

**线上（OpenMAIC）**：平台不会等学生操作完，时间窗结束就继续往下播，这一幕播完会自动进入下一幕。幕页面无法让平台暂停。所以要同时做到：

1. 练习放在一幕的**最后一句**（打包器强制检查），时间窗 `sec` 给足（按练习难度定，常用 30–120 秒）。揭晓答案和讲评放到下一幕。
2. 练习所在的那句台词明确说「请先点暂停，做完再继续」（没有「暂停」二字打包器会警告）；练习卡片上也写着「建议先点暂停」。
3. 学生做完后卡片显示「练习完成，点下一步继续」；提前做完可以手动点下一幕。
4. 交付说明里告诉用户：播放栏有「Auto-play」开关，关掉后是否会在每幕结束时停下**未验证**，请用户试一次。
5. 第 0 步核对：平台介绍里说测验场景「会等你」。如果最新版的原生测验场景能等待作答、且练习是选择题型，可以改用原生测验场景（其包格式本文未覆盖，需按最新代码确认）。

**离线验收版**：真正会等。练习开始后停住，直到幕页面调用 `SceneRuntime.practiceDone()` 或用户点「跳过练习」。字幕条会提示线上将在多少秒后继续。两种留白模式下都一样。

离线验收版还会把暂停和倍速同步给幕页面（`OFFLINE_PAUSE`、`OFFLINE_SPEED`，平台不会发送这两种消息）：暂停、切页时幕页面停表，并把页面上所有 CSS 动画和过渡冻结在当前帧（`document.getAnimations()`），恢复时按倍速继续。所以离线暂停时画面会冻结；线上暂停时当前句的画面仍会走完，这是离线和线上唯一的行为差别。

## 7. 配音：先规划，再由平台配

**原则：配音交给 OpenMAIC 生成，AI 在打包前把怎么配全部规划好。** 不管主 AI 是 Claude、Codex 还是 Gemini，规划的产物都一样：打包器输出的 `dist/voice_plan.md`（配音规划表）。

平台现状（2026-12-08 读源码 + 实测）：

- 平台配音只用主讲一个音色（主讲角色的 `voiceConfig`）。台词没有「说话人」字段，字幕上的说话人也都显示主讲。
- 「重新生成全部配音」只配当前一页，只在「工作台 → 编辑」里有；跳过文字为空格的静音留白。操作见 `platform_ops.md` 第 5 节。

规划规则：

1. **谁说的要听得出来**：非主讲角色的每句台词前加「名字说：」（例：助教小陈 →「小陈说：……」）。主讲不加。打包器按 `agents` 自动加，`text` 里不要手写。
2. **画面和声音同步不靠估算**：每拍的上屏动作都在这一拍开头（`r: 0`）。平台配出的语速再快再慢，画面都在这句话开始时出现。不要用「句中第百分之几」去对时间。
3. **配音读得对**：台词只写汉字读法（见第 2 节 `text` 的规则）。打包器列出的多音字、英文缩写，在配音后抽听。
4. **该停的地方停**：邀请思考的句子后面留白（第 5 节）。
5. **结论要读出来**：结论条的字在同一拍口播里一字不差地读出来。

规划表每拍一行：拍号｜说话人｜实际读出的文字（含前缀）｜句首上屏什么｜之后留白多久。导入后按它核对平台上的台词和配音。

**本地分角色配音（可选）**：用户要真正的两种声音，而且有能用的语音合成渠道时，按角色生成 `audio/audio-<n>.mp3`，打包时加 `--dub local --audio audio`。这时不加前缀，打包器会写入真实时长。导入前先听一遍。自制包里的音频导入后会保留（2026-12-03 实测静音 MP3；带人声的 MP3 走同一条通道）。

**不再使用控制台脚本 `tts_console.js`**：它调用平台的非公开配音接口，用户明确不要这种方式，v3.2 已删除。

## 8. 交付说明模板（写给用户）

1. 课程已导入的位置（课程名、在哪个文件夹），用了哪种导入方式（直接 / 两段式），平台上只有这一份。
2. 平台实测结果：逐页看过、抽播过的位置，留白停够多少秒，结论有没有读出来。
3. 配音：平台自动配音，已配 N/N 句；非主讲角色的台词带「名字说：」前缀；抽听了哪几句，发现的读音问题和处理结果。
4. 练习模式：提醒学生先暂停再动手；关掉 Auto-play 后是否每页停下（未验证就写未验证）。
5. 已知限制：只有一个音色；暂停时当前句的画面会走完；倍速时画面不加速。
6. 以后要改课：小改在平台编辑器里改；改网页只写回那一页；大改重新打包，新课测完后删除旧课。
7. 本次的过程记录已写入知识库的哪一页。

## 9. 已验证 / 未验证事项

2026-12-08 新增实测：

- 平台保存整课的耗时取决于幕页面 HTML 总量，波动大。330 KB 以上多次 502；网页对所有失败都报「无效文件」；网页报错后服务器仍可能存好。
- 两段式导入（骨架包 + 逐页写回）可行，15 页逐页写回全部成功，每页 0.7–5.7 秒。
- 文字为空格的静音 speech：导入保留、按时长停留、字幕空白、平台配音跳过。
- 平台页面能加载外链脚本和样式（jsDelivr 实测）。
- 平台配音只用主讲音色；`speech.voice` 不起作用；「重新生成全部配音」只配当前页，只在工作台编辑模式出现。
- 编辑器能改台词、增删动作、重新配音，没有改互动网页代码的入口。

仍未验证：

- `widgetConfig` 自定义字段导入后是否原样保留
- `widgetType` 除 `"game"` 外的取值
- 关闭 Auto-play 是否在每幕结束时停下
- 原生测验场景的包格式和等待行为
- 平台工作台里的「和 AI 一起改」能否可靠地修改互动网页
