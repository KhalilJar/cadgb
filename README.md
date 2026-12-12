# cadgb

**中文工程制图样板库** — 给 [ezdxf](https://ezdxf.readthedocs.io/) 补上中国制图规范里那一层：
图框、标题栏、分层配色、线宽、真标注、标高符号、图例，以及一个能提前发现"假标注 / 字体吃中文"的检查器。

`cadgb` adds the conventions of Chinese engineering drawings on top of ezdxf: A0–A4 frames with
binding margins, a GB/T 10609.1-style title block, a 14-layer palette with ACI colours and
lineweights, real `DIMENSION` entities, GB/T 50001 elevation marks, north arrow, legend, and a
lint pass that catches the mistakes a preview cannot show.

[![CI](https://github.com/KhalilJar/cadgb/actions/workflows/ci.yml/badge.svg)](https://github.com/KhalilJar/cadgb/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/cadgb.svg)](https://pypi.org/project/cadgb/)
[![Python](https://img.shields.io/pypi/pyversions/cadgb.svg)](https://pypi.org/project/cadgb/)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

下面三张是用**同一套代码**生成的真实工程图纸（`cadgb` 就是从这份绘图脚本里提炼出来的）：

| 总平面布置图　1:100 | 工艺高程图　横 1:100 / 竖 1:50 | 主体设备结构图　1:50 |
|:---:|:---:|:---:|
| ![](https://raw.githubusercontent.com/KhalilJar/cadgb/main/docs/images/plan.png) | ![](https://raw.githubusercontent.com/KhalilJar/cadgb/main/docs/images/elevation.png) | ![](https://raw.githubusercontent.com/KhalilJar/cadgb/main/docs/images/structure_ao.png) |

三层图分别演示了三件最难自动化的东西：**构筑物编号与图例**、**竖向放大后的双比例标注**、**剖面线与真尺寸链**。

---

## 为什么需要它

ezdxf 提供的是**图元**（线、圆、标注），不是**图样**。真正交图时，每个项目都要重抄一遍这些事：

| 常被重抄的东西 | cadgb 里的位置 |
|---|---|
| 图框留多少装订边、A0~A4 怎么放 | `Sheet.frame()` |
| 标题栏 180×40 怎么分格、字段写什么 | `frame.py` / `fill_title()` |
| 哪些图层什么颜色、什么线宽、什么线型 | `layers.py`（14 层） |
| 标高符号按 GB/T 50001 怎么画 | `elevation()` |
| 竖向 1:50、横向 1:100 时尺寸怎么反算 | `DIM-EV` 样式 + `factor=` |
| 中文字体为什么会显示成 `?` | `lint()` 会直接告诉你 |

## 安装

```bash
pip install cadgb
pip install "cadgb[render]"    # 需要 PNG 预览时（依赖 matplotlib）
```

## 快速开始

```python
import cadgb

dwg = cadgb.new_document(scale=100)          # 1:100，单位 mm
sheet = dwg.sheet()                          # 绑定了比例的画布

# 图框 + 标题栏（字段名见下表）
sheet.frame(
    "A2",
    project="某污水处理站",
    drawing_name="总平面布置图",
    scale_text="1:100",
    drawing_no="水-01",
    designer="张三",
    date="2026-12",
)

# 图元：全部在"模型空间真实尺寸"下画，比例由库处理
sheet.rect(0, 0, 12000, 8000, layer=cadgb.L_POOL)      # 池体，蓝色
sheet.line(0, 7000, 12000, 7000, layer=cadgb.L_WATER)  # 水面线，虚线
sheet.txt("调节池  12.0x8.0  H=3.5", 6000, 4000, 3.0)  # 字高 3 mm

# 标注：生成真正的 DIMENSION 实体，不是"线+文字"
sheet.hdim((0, 0), (12000, 0), base=(6000, -1500))
sheet.vdim((0, 0), (0, 8000), base=(-1500, 4000), style="DIM-EV")  # 竖向按 1:50 反算

# 符号
sheet.elev(12000, 7000, "+1.20")        # 标高符号，尖端指向该点
sheet.north(15000, 9000)                # 指北针
sheet.legend(0, -6000, [("pool", "构筑物"), ("pipe", "工艺管线")])

dwg.save("plan.dxf")

for warning in cadgb.lint(dwg.doc):     # 交图前自检
    print("lint:", warning)
```

渲染预览：

```python
cadgb.render_png("plan.dxf", "plan.png", paper="A2", scale=100, monochrome=True)
```

上面这段代码的完整产出（`cadgb sample` 命令生成的就是它）：

![cadgb 最小示例](https://raw.githubusercontent.com/KhalilJar/cadgb/main/docs/images/sample.png)

## 核心对象

| 对象 | 作用 |
|---|---|
| `new_document(scale, ...)` → `Drawing` | 建 DXF：单位 mm、`$LTSCALE`/`$DIMSCALE` 随比例、创建 `DIM`/`DIM-EV` 标注样式、装入 14 个图层 |
| `Drawing.sheet()` → `Sheet` | 画图门面：图元 / 文字 / 标注 / 符号 / 图框，内部按 `scale` 缩放 |
| `Sheet.frame(kind, **fields)` | 图框 + 标题栏，`kind` 取 `A0`~`A4` |
| `Sheet.hdim / vdim / rdim` | 真 `DIMENSION`，支持 `style=`、`factor=`、`text="<>"` |
| `Sheet.elev / arrow / north / legend` | 标高、流向箭头、指北针、图例（`pool/building/road/green/pipe/water/fence/dimension`） |
| `inspect_doc / inspect_dxf` | 统计实体、标注数、`*D` 块、图层、单位 |
| `lint(doc)` | 返回问题清单：假标注、同类色、SHX 字体吃中文、`?` 文字 |

标题栏可填字段：`project`、`drawing_name`、`scale_text`、`drawing_no`、`designer`、`drafter`、`checker`、`approver`、`date`、`unit_text`。

## 命令行

```bash
cadgb sample -o demo.dxf --png     # 生成 A3 演示图 + PNG
cadgb check demo.dxf               # 打印统计与 lint 结果
cadgb render demo.dxf -o demo.png --paper A3 --scale 50 --mono
```

## 关于 lint：它挡的是三种"看不出来"的事故

1. **假标注**：尺寸是用线+文字摆出来的，AutoCAD 里改图不会联动，而且和几何一错位就全错。
   → `no DIMENSION entities — dimensions are probably lines+text`
2. **字体吃中文**：文字样式指向 `txt.shx`/`simplex.shx` 这类只有 ASCII 的 SHX 字体，中文全变 `?`。
   → `text style 'Standard' uses font 'txt.shx', which has no CJK glyphs`
3. **全同色**：所有图层都是 7 号色，图看起来"平"。
   → `every layer uses the same colour`

LX 预览图看不出这些问题，所以用程序查。

## 已知限制

- 只覆盖 GB 常用图幅 A0–A4 与一种 180×40 标题栏版式；会签栏、加长幅面未实现。
- 字体在 DXF 里只存文件名，**能否显示取决于打开图纸的机器**；`guess_font()` 只做本机探测。
- **不生成 DWG**。DWG 是专有格式，请用下列方式之一转换：
  ```bat
  :: 已装 AutoCAD（无需打开界面）
  accoreconsole.exe /i plan.dxf /s save2018.scr
  :: save2018.scr 内容: FILEDIA / 0 / SAVEAS / 2018 / plan.dwg
  ```
  也可以用 ODA File Converter 或 Teigha 免费转换器。
- 高程图竖向放大时，需自行在样式里调整反算系数（默认 `DIM-EV` 为 0.5）。

## 开发

```bash
pip install -e ".[dev,render]"
python -m pytest -q
python -m build
python -m twine check dist/*
```

## 发布

1. 在 PyPI 配置 Trusted Publisher（仓库 `KhalilJar/cadgb`、workflow `release.yml`、environment `pypi`）。
2. 打 tag：`git tag v0.1.0 && git push --tags` → Actions 自动构建并发布。

## License

MIT
