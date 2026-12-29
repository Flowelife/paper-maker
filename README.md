# paper-maker

由结构化 JSON（或 Markdown 初稿）生成符合课程模板的中文论文 DOCX 的工具，
同时是一个可直接被 Agent 加载的 Skill（见 [`SKILL.md`](SKILL.md)）。

字体字号、标题编号、三线表、OMML 公式、分节页码、目录域全部由程序写入，
正文输入只描述结构——**不要手工改 Word 格式**，改输入后重新构建即可。

## 特性

- **两种输入**：结构化 JSON，或 Markdown 初稿（`md2json` 解析后走同一构建管线）。
- **版式由程序保证**：一级标题黑体小二居中分页，二/三级黑体小三/四号，
  正文宋体 + Times New Roman 小四、首行缩进 2 字符、行距 1.3。
- **三线表**：上下框线 1.5 磅、表头下框线 0.75 磅，宽度等于版心，单元格居中。
- **带框代码块**：Markdown 围栏代码块渲染为四边单线边框的文本框，
  宽等于版心，框内等宽字体逐行保留，长代码可跨页。
- **公式**：行内/行间公式生成 OMML 标准公式对象，行间公式右端自动编号 `（章-序）`。
- **分节页码**：封面与目录无页眉页脚，摘要页码 I、II，正文页码 1、2、3；
  目录为 `TOC \o "1-3" \h \u` 域，打开时自动更新。
- **封面**：内置默认封面模板（占位符版，无个人信息），也支持把一份成稿的封面
  （含页眉图片）完整复制到另一份文档，兼容 `.doc`。

## 依赖

核心构建仅依赖 Python 标准库（建议 Python 3.10+），无需安装第三方包。

可选依赖（仅 Windows）：

| 包 | 用途 |
| --- | --- |
| `pywin32` | 通过 COM 调用本机 WPS（`KWPS.Application`）或 Microsoft Word（`Word.Application`），实现目录/域刷新、PDF 导出与 `.doc` ↔ `.docx` 转换 |

```bash
pip install pywin32
```

`pywin32` 只是调用入口，还需要本机实际安装 WPS 或 Microsoft Word。
未安装 `pywin32` 或没有 WPS/Word 时，`build` 仍可生成 docx，
目录页码会在用 WPS/Word 打开文档时更新；但 `finalize` 与 `.doc` 转换不可用。

## 快速开始

```bash
# 由 JSON 构建（默认套用 assets/cover.docx，并用 meta 填充）
python scripts/papermaker.py build paper.json -o out/论文.docx

# 由 Markdown 初稿直接构建
python scripts/papermaker.py build 课程设计论文_初稿.md -o out/论文.docx

# 先把 Markdown 转成 JSON 审校，再构建
python scripts/papermaker.py md2json 课程设计论文_初稿.md -o out/paper.json
python scripts/papermaker.py build out/paper.json -o out/论文.docx

# 刷新目录页码并导出 PDF（需要 WPS/Word）
python scripts/papermaker.py finalize out/论文.docx --pdf out/论文.pdf

# 自检：标题层级、分节、页码格式
python scripts/papermaker.py inspect out/论文.docx
```

仓库自带可直接运行的示例：

```bash
python scripts/papermaker.py build references/example-paper.md -o out/example.docx
python scripts/papermaker.py build references/example-paper.json -o out/example.docx
```

## 命令

| 子命令 | 作用 |
| --- | --- |
| `build <json\|md> -o out.docx` | 生成论文；`--cover-from A` 复制封面；`--header "…"` 自定义页眉；`--refresh auto\|always\|never` 控制目录刷新；`--max-figure-cm` 图片宽度上限（默认 14） |
| `md2json <md> -o paper.json` | Markdown → 结构化 JSON |
| `cover --from A --to B [-o C]` | 复制封面；A/B 可为 `.docx` 或 `.doc` |
| `finalize out.docx [--pdf out.pdf]` | 更新域与目录，可选导出 PDF |
| `inspect out.docx` | 结构摘要（调试/自检） |

## 输入格式

JSON 根对象包含 `meta`（题目、课程、姓名、学号、指导教师等）、`cover`、
`abstract`、`toc`、`body`、`references`、`appendix`；正文由块组成，
块类型包括标题、段落、图片、表格、公式、列表与代码。
标题只写文字不写编号，编号由程序生成，输入已带编号会被规范化。

Markdown 初稿会被映射到同一结构：标题、摘要/Abstract、表格与表题/表注、
图片与图题、`$$` 公式、围栏代码块、列表，以及“封面信息”表到 `meta` 的映射。

字段细节见 [`references/input-schema.md`](references/input-schema.md)，
版式规范见 [`references/format-spec.md`](references/format-spec.md)，
完整案例见 [`references/examples.md`](references/examples.md)，
报错排查见 [`references/errors.md`](references/errors.md)。

## 封面

默认使用 `assets/cover.docx`，构建时用 `meta` 填充 `{{title}}`、`{{course}}`、
`{{student_id}}` 等占位符。套用学校模板封面：

```bash
python scripts/papermaker.py build paper.json -o out/论文.docx --cover-from 学校模板.docx

# 或把成稿封面复制到已有文档
python scripts/papermaker.py cover --from 成稿.docx --to out/论文.docx
```

从成稿重新生成脱敏的默认封面模板：

```bash
python scripts/make_default_cover.py 新成稿.docx -o assets/cover.docx
```

## 目录结构

```
SKILL.md                 Skill 说明（Agent 加载入口）
README.md                本文件
scripts/                 完整脚本程序
  papermaker.py          入口（CLI）
  build_exe.py           打包为单文件程序
  package_skill.py       打包技能为 zip
  make_default_cover.py  从成稿重新生成默认封面模板
  src/papermaker/        实现
references/              使用细节与示例输入
assets/                  默认封面模板与示例图片
tests/                   回归测试
```

## 打包

```bash
# 单文件程序（产物写入 dist/，已内嵌 assets/；请在目标平台现打包）
python -m pip install pyinstaller
python scripts/build_exe.py

# 技能包 zip（仅含 SKILL.md、scripts/、references/、assets/）
python scripts/package_skill.py
```

仓库不提交二进制产物。

## 开发

```bash
python -m unittest discover -s tests -v
```

## 许可证

[MIT](LICENSE)
