# feynman-review-site（费曼分层刷分复习网站构建 Skill）

[English](./README.md) | **简体中文**

[![License: CC BY-NC-SA 4.0](https://img.shields.io/badge/License-CC_BY--NC--SA_4.0-191C22.svg)](./LICENSE)
[![Agent Skill](https://img.shields.io/badge/Agent_Skill-v1.1.0-D64531.svg)](./SKILL.md)
[![Offline HTML](https://img.shields.io/badge/Output-零依赖离线单页-2B547E.svg)](#核心特性)

一个面向大学期末考、专业课与资格证备考的开源 **Agent Skill**。安装后，直接把你的课程 PPT/PDF、笔记与课后题交给 AI，它就能按标准化流水线帮你构建出一套**手机端单手友好、零外部依赖、浅/深双模同步、免费托管在 GitHub Pages** 的费曼分层刷分复习网站。

![内科护理学分层刷分全中文实战展示](./assets/showcase_nursing_cn.png)

> 上图为真实备考项目实拍（8 大系统 863 题，搭配可选的 [`constructivist-medical-atlas`](https://github.com/luminie0429/constructivist-medical-atlas) 构成主义器官皮肤）；本 Skill 默认输出零插画负担的清爽无皮肤版本（见下方示例课截图）。

---

## 为什么做这个 Skill

备考高密度记忆与理解类科目时，单纯让 AI 总结大纲往往变成一大片看不完的 Markdown；随便生成的网页又常塞满干扰注意力的废话小字，或者引入外部 CDN，在微信和 iOS 手机端直接打不开。

`feynman-review-site` 提炼自一场覆盖 8 大模块、860+ 题的真实闭卷期末实战，完整封装为跨学科可复用的构建引擎：

- **本地零额度提取课件**：用 `PyMuPDF` / `python-pptx` 在本地提取 `.pdf` / `.pptx` 原文、表格、**老师标红重点（🔴）**、加粗词与高频外文专业词，仅把疑似乱码页或纯扫描图页导出为 PNG 交由 AI 精准识图，大幅节省大模型 Token。
- **反完美主义三层推进（`60% → 80% → 90%`）**：先吃透 `60% 掌握` 核心采分点，再刷 `80% 熟悉` 鉴别对比与 `90% 了解` 细节（各分层名称均可在 `course_config.json` 自定义）。
- **零闪白三模式主动提取引擎**：
  1. **题眼闪卡**：正面精炼题眼 + 真实进度联动的淡灰轻提示，轻点卡片原地展开采分点（红字加粗）与粘底单手双键。
  2. **涂黑费曼（三态精准标错）**：点 1 下原地揭晓 → 背错了再点 1 下亮起**荧光黄**并自动收入错题 → 再点 1 下收回黑块。开启「错题」模式二刷时，会背的空默认浅色敞开，只把荧光黄错点收成黄边黑块定向重考。
  3. **题库刷题（单选 + 多选）**：自动解析标准化中英文 Markdown 题库，内置 L0–L4 最小必要校订规范与未定案答案拦截，作答原地标色并展开极简 2 行对比表。
- **注意力保护、全场景断点续刷与浅/深双模同步**：采用 70/22/8 骨纸白浅色 + 深炭墨暗黑双主题，首帧渲染前零闪白同步、苹果液态玻璃风格 ☀️/🌙 滑块开关，首次打开用 **4 步聚光灯毛玻璃向导**（配右上角 `?` 重播键）替代常驻说明；内置「不背单词式」**全场景断点续刷**，误触底栏切模式、切章节/分层、跨模块切换或刷新关闭浏览器后，依然精准回到上次停下的那一题。
- **免费跨端部署**：纯静态 HTML + `localStorage` 本地进度持久化，3 分钟上传 **GitHub Pages**，iPhone Safari（支持添加到主屏幕全屏刷题）、安卓浏览器与微信打开即用。

---

## 学科适用范围说明（坦诚边界）

这套方法侧重「主动提取 + 概念辨析 + 采分点默写」，并非所有学科都适合：

| 适配度 | 典型学科 | 使用建议 |
| --- | --- | --- |
| 🟢 **高度契合** | 医学、护理、药学、法学、心理学、生物学、历史、政治、管理学、教育学、专业外文术语、各类执业资格考试 | 高密度概念辨析、阈值数字、简答框架与案例分析，直接套用闪卡 + 三态费曼 + 题库三件套。 |
| 🟡 **部分适用** | 计算机基础（操作系统 / 计网 / 数据库）、经济学、金融学理论 | 适合背诵协议机制、复杂度、核心定义与优劣对比；需额外配合编程题或计算题练习。 |
| 🔴 **不推荐** | 高等数学、线性代数、大学物理多步推导、算法手撕代码 | 强依赖多步符号推导与实操调试的科目，老老实实动笔刷题或写代码更高效。 |

---

## 安装方式

**单个 AI 编程智能体即可跑通全流程**，完整兼容 **Antigravity**、**Claude Code**、**OpenAI Codex** 与 **Cursor**：

### 方式一：一行命令安装（`skills` CLI）
```bash
npx skills add luminie0429/feynman-review-site
```

### 方式二：克隆到对应智能体的 Skill 目录

| AI 智能体 | 技能安装目录 | 安装命令 |
| --- | --- | --- |
| **Antigravity** | `~/.gemini/config/skills/feynman-review-site` | `git clone https://github.com/luminie0429/feynman-review-site.git ~/.gemini/config/skills/feynman-review-site` |
| **Claude Code** | `~/.claude/skills/feynman-review-site` | `git clone https://github.com/luminie0429/feynman-review-site.git ~/.claude/skills/feynman-review-site` |
| **OpenAI Codex** | `~/.codex/skills/feynman-review-site` | `git clone https://github.com/luminie0429/feynman-review-site.git ~/.codex/skills/feynman-review-site` |
| **Cursor** | `.cursor/skills/feynman-review-site` | `git clone https://github.com/luminie0429/feynman-review-site.git .cursor/skills/feynman-review-site` |

### Python 依赖（仅本地提取 PDF/PPTX 时需要）
```bash
pip install -r requirements.txt
```
> 打包单模块 HTML（`build_module_html.py`）与总站（`build_site.py`）**仅依赖 Python 3.9+ 标准库**；若本机装有 Node.js，还会自动执行全段 `node --check` 语法质检。

---

## 怎么用（给同学的一句话指令）

安装好 Skill 后，直接把你的课程文件夹发给 AI 并说：

> 「调用 `feynman-review-site` Skill，带我一步步把这个文件夹里的课件和练习题，做成可以部署到 GitHub Pages 的手机端分层刷分复习网站。」

AI 会按 [`SKILL.md`](./SKILL.md) 里的 6 步流程带你完成：
1. **课程对齐**：确认学科适配度、模块拆分、自定义分层名称、是否需要外文专业术语直译卡、是否开启高严谨度事实核验。
2. **本地零额度提取**：运行 `scripts/extract_courseware.py` 提取文本与标红词，只对异常/纯图页做识图复核。
3. **分层提炼与题库清洗**：产出 `60%/80%/90%` 知识骨架，并按 `references/quiz_standardization_v2.md`（L0–L4 最小必要校订 + 独立日志）清洗原始题库。（医学/法学等高严谨考试可选启用 `references/fact_check_protocol_v1.md` 做交叉事实核验。）
4. **编译单模块离线 HTML**：生成 `<module>_data.json` 并运行 `scripts/build_module_html.py`，自动拦截缺答案（`待补充/待核验`）、`undefined` 字段、外链与闪白回归。
5. **一键打包总站与 ZIP**：运行 `scripts/build_site.py` 生成带浅/深双模切换与进度汇总的 `deploy/site_deploy_v1/` 与同名 `.zip`。
6. **免费上线 GitHub Pages**：按 `references/github_pages_deploy_guide.md` 拖拽上传或一行 `gh` 命令发布，发链接到微信即可全班开刷。

---

## 30 秒本地跑通公开示例课（零隐私数据）

仓库内置了一套纯公开教材内容的 **《认知心理学导论》** 无皮肤默认版示例课（2 个模块共 18 题，涵盖工作记忆、衰减模型、遗忘曲线、双加工理论与三大启发式）：

![无皮肤默认版四屏展示（含三态荧光黄费曼特写）](./assets/site_showcase.png)

```bash
python scripts/build_site.py examples/demo_psychology/course_config.json --version v1 --rebuild-modules
```

用浏览器打开 `examples/demo_psychology/deploy/site_deploy_v1/index.html`，即可立刻体验浅/深双模主页、4 步聚光灯引导、题眼闪卡、三态涂黑费曼与多选题库。

---

## 可选视觉皮肤联动

本仓库默认提供**清爽无皮肤版**，零插画素材负担、适配任何学科。

如果你制作的是医学、解剖、护理或生命科学复习站，想给主页每张卡片叠上透明底构成主义器官图腾，可以无缝搭配配套开源 Skill：
👉 **[luminie0429/constructivist-medical-atlas](https://github.com/luminie0429/constructivist-medical-atlas)**

只需在 `course_config.json` 对应模块的 `"icon"` 字段填上透明 PNG/WebP 路径，`build_site.py` 会自动复制素材并启用渐进液态玻璃面纱与安全栏宽排版，无需改动一行前端代码。

---

## 目录结构

```text
feynman-review-site/
├── SKILL.md                                  # 核心 Agent Skill 指令（中英文双触发）
├── README.md / README_CN.md                  # 中英双语说明文档
├── LICENSE                                   # CC BY-NC-SA 4.0（署名-非商业-相同方式共享）
├── requirements.txt                          # pymupdf, python-pptx（课件提取依赖）
├── assets/
│   ├── site_showcase.png                     # 无皮肤默认版四屏展示（英文注释）
│   └── showcase_nursing_cn.png               # 实战成品四屏展示（全中文注释 · 含器官皮肤）
├── scripts/
│   ├── extract_courseware.py                 # 本地零额度 PDF/PPTX 提取与质检报告
│   ├── build_module_html.py                  # 模块 HTML 编译器 + 中英文题库解析器
│   └── build_site.py                         # 多模块总站打包器 + ZIP 导出
├── templates/
│   └── template_v3.html                      # 零闪白三模式手机端前端母版
├── references/
│   ├── data_schema_v1.md                     # 数据 JSON、`{{...}}` 标记与总站配置说明
│   ├── quiz_standardization_v2.md            # L0–L4 题库清洗与双层校订日志 SOP
│   ├── fact_check_protocol_v1.md             # 高严谨学科可选事实核验提示词
│   └── github_pages_deploy_guide.md          # 零基础 GitHub Pages 部署与 iOS 主屏幕指南
└── examples/
    └── demo_psychology/                      # 公开领域认知心理学可运行示例课
```

---

## 许可协议

本项目采用 **[CC BY-NC-SA 4.0（署名-非商业性使用-相同方式共享 4.0 国际）](./LICENSE)** 许可协议发布：

- **允许**：同学、个人学习与非盈利社区免费下载、修改与自用（须保留署名 `luminie0429`）；
- **禁止商用**：未经作者书面许可，禁止用于任何商业盈利场景（含闲鱼/小红书付费倒卖模板、商业培训机构课程打包、付费小程序或商业 SaaS 集成）；
- **相同方式共享**：基于本项目的二次修改与再分发须沿用同一 **CC BY-NC-SA 4.0** 协议。

欢迎提 Issue、PR 或分享你用这套工作流做出的复习站。
