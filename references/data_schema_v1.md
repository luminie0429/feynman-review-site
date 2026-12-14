# Data Schema Reference (`course_config.json` & `<module>_data.json`)

> `feynman-review-site` separates course content (pure JSON + Markdown) from the mobile frontend engine (`templates/template_v3.html`), so your AI only authors clean data while Python scripts guarantee valid syntax, zero `undefined`, and zero external links.

---

## 1. Module Data File (`<module>_data.json`)

Passed to `scripts/build_module_html.py` (or referenced via `data_file` in `course_config.json`):

```json
{
  "course_name": "认知心理学导论",
  "course_slug": "cog_psych",
  "module_name": "注意与记忆",
  "slug": "memory",
  "version": "v1",
  "lang": "zh-CN",
  "all_chapter_label": "全部",
  "chapters": ["注意机制", "记忆模型", "遗忘规律"],
  "tiers": [
    { "id": 60, "label": "60% 掌握", "short": "掌握" },
    { "id": 80, "label": "80% 熟悉", "short": "熟悉" },
    { "id": 90, "label": "90% 了解", "short": "了解" }
  ],
  "flashcards": [
    {
      "id": "fc-mem-01",
      "chapter": "记忆模型",
      "tier": 60,
      "emphasis": true,
      "isForeign": false,
      "front": "哪套经典模型把工作记忆拆成中央执行系统、语音环路、视空间画板与情景缓冲器？",
      "topic": "Baddeley 工作记忆模型",
      "points": [
        "{{中央执行系统}}负责注意分配与认知控制，容量有限",
        "{{语音环路}}处理言语与声学信息，{{视空间画板}}处理视觉与空间表征",
        "2000 年新增{{情景缓冲器}}，用于整合多模态信息并与长时记忆对接"
      ]
    },
    {
      "id": "fc-mem-en-01",
      "chapter": "记忆模型",
      "tier": 60,
      "emphasis": false,
      "isForeign": true,
      "front": "Working Memory / Central Executive",
      "topic": "英文核心术语直译",
      "points": [
        "Working Memory = {{工作记忆}}（短时存储并同步在线加工信息的系统）",
        "Central Executive = {{中央执行系统}}（核心调度与抑制控制模块）"
      ]
    }
  ],
  "feynman_items": [
    {
      "id": "fm-mem-01",
      "chapter": "遗忘规律",
      "tier": 60,
      "qType": "简答",
      "question": "简述艾宾浩斯遗忘曲线的核心规律及两条抗遗忘策略。",
      "answer": "1. 核心规律：遗忘进程呈现{{先快后慢}}，学习后最初{{20分钟至1天}}内遗忘率最高，之后趋于平缓。\n\n2. 抗遗忘策略：\n① {{间隔重复}}（分散练习优于考前集中突击）；\n② {{提取练习}}（主动回忆与自测比被动重读更有效）。"
    }
  ],
  "quiz_items": [
    {
      "id": "qz-mem-trap-01",
      "chapter": "记忆模型",
      "tier": 60,
      "tag": "易混数字",
      "question": "Miller (1956) 提出的经典短时记忆容量广度是多少？",
      "options": ["3 ± 1 个组块", "5 ± 1 个组块", "7 ± 2 个组块", "12 ± 2 个组块"],
      "answer": 2,
      "compare": [
        ["Miller (1956)", "7 ± 2 个组块（Chunks），通过组块化扩大承载信息量"],
        ["Cowan (2001)", "后续研究认为纯注意焦点容量更接近 4 ± 1 个组块"]
      ]
    }
  ],
  "quiz_files": [
    {
      "path": "./quiz_memory.md",
      "chapter": "注意机制",
      "slug": "mem-ch1",
      "meta": {
        "1": {
          "tier": 60,
          "tag": "课后题 · 滤波器模型",
          "compare": [
            ["Broadbent 早期选择", "按物理特征全或无过滤，未注意通道不进入语义加工"],
            ["Treisman 衰减模型", "未注意通道信号被减弱，高阈值词（如自己名字）仍可激活"]
          ]
        }
      }
    }
  ]
}
```

### Key Markup & Validation Rules
1. **Inline `{{...}}` Syntax**:
   - Inside `flashcards[].points`: renders as **Vermilion Red Bold** emphasis (`<span class="hl">`).
   - Inside `feynman_items[].answer`: converts into **3-state interactive black cloze blocks** (Tap 1 → reveal; Tap 2 → fluorescent yellow mistake mark + auto-added to Wrong set; Tap 3 → hide back to black).
2. **Required Non-Empty Fields** (enforced at build time to eliminate runtime `undefined`):
   - `flashcards`: `id`, `chapter`, `tier`, `front`, `topic` (alias `disease`), `points` (non-empty string list). Optional: `emphasis` (alias `pptRed`), `isForeign` (alias `isEn`).
   - `feynman_items`: `id`, `chapter`, `tier`, `qType`, `question`, `answer`.
   - `quiz_items`: `id`, `chapter`, `tier`, `tag`, `question`, `options` (≥ 2 strings), `answer` (`0`-based integer for single-choice, or sorted list of integers like `[0, 2, 3]` for multi-select), `compare` (list of `[key, value]` pairs).
3. **Quiz Markdown Parsing (`quiz_files`)**:
   - Supports both Chinese (`### 第 N 题` / `**题干**：` / `**正确答案：B（...）**`) and English (`### QN` or `### Question N` / `**Question**:` / `**Answer: B (...)**`).
   - Supports single-select (`B`) and multi-select (`ACD`), options `A`–`F`.
   - Automatically halts compilation if any answer is missing, out of range, or marked `待补充` / `待核验` / `TBD`.

---

## 2. Site Hub Config (`course_config.json`)

Passed to `scripts/build_site.py`:

```json
{
  "course_slug": "cog_psych",
  "course_title": "认知心理学导论 · 分层刷分",
  "short_title": "认知心理",
  "course_subtitle": "60% 掌握 → 80% 熟悉 → 90% 了解",
  "version": "v1",
  "lang": "zh-CN",
  "deploy_dir": "deploy",
  "footer_note": "iPhone 点 Safari 底部「分享 → 添加到主屏幕」即可全屏离线刷题",
  "tiers": [
    { "id": 60, "label": "60% 掌握", "short": "掌握" },
    { "id": 80, "label": "80% 熟悉", "short": "熟悉" },
    { "id": 90, "label": "90% 了解", "short": "了解" }
  ],
  "mode_labels": {
    "flashcard": "题眼闪卡",
    "feynman": "涂黑费曼",
    "quiz": "题库刷题",
    "flashcard_short": "闪卡",
    "feynman_short": "费曼",
    "quiz_short": "题库"
  },
  "modules": [
    {
      "num": "01",
      "name": "注意与记忆",
      "ver": "v1",
      "slug": "memory",
      "data_file": "./memory_data.json",
      "out_file": "memory.html",
      "tags": ["选择性注意", "工作记忆", "遗忘曲线"],
      "icon": ""
    }
  ],
  "upcoming": []
}
```

- **Skinless Default**: leave `"icon": ""` (or omit it). Cards render with clean full-width typography on 70/22/8 Bone Paper Light & Deep Charcoal Dark surfaces.
- **Optional Visual Skin Slot**: provide a relative path to a transparent PNG/WebP icon (for example, medical icons generated with `luminie0429/constructivist-medical-atlas`). `build_site.py` copies it to `assets/` and automatically activates the progressive liquid-glass veil layout.
