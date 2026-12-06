# SUEPA — Simplified Unified Electrophoresis Photo Annotator

**SUEPA** is a desktop tool for annotating and measuring gel electrophoresis /
Western blot photos. Click lanes and bands, measure migration distance and
thickness, calibrate against marker proteins, fit a standard curve, calculate
apparent molecular weights, measure band grayscale, and export an annotated
image plus CSV tables.

**SUEPA** 是一个用于凝胶电泳 / Western blot 照片的桌面标注与测量工具：
点击泳道与条带，测量条带中心到加样参考线的距离和条带厚度；输入 Marker
分子量后自动拟合标准曲线、换算每条带的表观分子量、测量条带灰度；最后导出
带标注的 PNG 与 CSV。界面使用系统原生 Tk/ttk 控件，支持高 DPI 屏幕。

![SUEPA interface](docs/screenshot.png)

> **Name:** SUEPA = **S**implified **U**nified **E**lectrophoresis **P**hoto **A**nnotator.
> 中文：SUEPA 凝胶电泳照片标注器。  
> **Version:** 0.4.4

## 功能

- **原生控件界面**：右侧为 Tk/ttk 标签页、原生复选框与按钮，字号 11 pt，
  高 DPI 下也清晰；不再使用画在图上的小型 Matplotlib 控件。
- **图片处理**：裁剪（框选）→ 应用 / 取消；水平翻转图片（会镜像泳道并重新编号）；
  命令行还支持 `--rectify` 自动提取凝胶区域、`--manual-corners` 手动点四角。
- **泳道与条带**：点击泳道中心自动编号；点击条带上、下边缘完成一条带。
- **泳道手动命名**：在“条带标注”页选择泳道序号，输入任意名称（如 `0h`、`1h`、
  `si-NC`、`TGF-β`）并应用；也可随时恢复 `1、2… / M` 自动编号。
- **距离与厚度**：以加样参考线为基准，输出条带中心距离和厚度（mm 或 px）。
- **Marker 分子量**：在 “Marker / 定量” 页选择泳道、设为/取消 Marker、
  选择单位 **kDa（蛋白）或 bp（核酸）**，按条带从上到下输入数值并应用。
- **标准曲线**：对 Marker 的距离–log10(分子量) 做线性拟合，显示方程与 R²；
  同时给出全局拟合分子量和分段插值分子量（超出 Marker 范围的拟合值标 `~`）。
- **条带分子量**：填入 Marker 后，所有非 Marker 条带旁自动显示计算分子量
  （可在“显示图层 → 所有条带分子量”关闭）；Marker 标尺对边缘和中间
  Marker 泳道都显示。
- **条带名称**：条带列表点选 + 名称表单；文字/箭头可用 **黑 / 白 / 红** 预设，
  也可自定义颜色；可显示或不显示计算分子量、标注在左侧/右侧/自动；
  默认画在图片内部，也可切到图像外侧。
- **泳道名称颜色**：泳道标签同样支持黑 / 白 / 红。
- **字体大小**：泳道标签和“条带名称/分子量”文字的字号可在“显示图层”页手动调整；条带名称与分子量共用同一个字号。
- **指示剂前沿（dye front）**：点击标注、删除，或直接输入距离 mm 设置。
- **灰度测量**：每条带的平均/最小/最大灰度、背景、净信号、面积。
- **显示图层**：15 个复选框，逐项控制输出版式；`测量图 / 论文图 / 极简 /
  全部显示 / 全部隐藏` 五个预设。
- **编辑 / 撤销**：上一条/完成/跳过/撤销泳道；撤销最后一条带、清空本泳道、
  取消未完成条带、删除条带（点选）、重设参考线；保存后可返回编辑。
- **导出**：标注图 PNG、主测量长表 CSV、标准曲线/灰度定量 CSV。
- **命令行**：支持指定图片、演示模式、从已有 CSV 还原重绘、论文样式输出。

## 界面

右侧是六个标签页：

- **图片处理**：`裁剪（框选）` → 拖动矩形 → `应用裁剪` / `取消裁剪`；
  `水平翻转图片` 会把图像和泳道一起镜像，并按从左到右重新编号。
- **显示图层**：15 个复选框，逐项控制输出内容；五个预设按钮；
  底部可调 **泳道字号 / 条带（含分子量）字号**。
  其中 **名称在图片内** 默认勾选：条带名称画在图像内部（白底、可读）；
  取消勾选则回到图像外侧的标签列。**所有条带分子量** 默认勾选：
  填入 Marker 后，每个非 Marker 条带旁自动显示计算分子量。
- **编辑 / 撤销**：上一条泳道、完成本泳道、跳过本泳道、撤销上一条泳道；
  撤销最后一条带、清空本泳道、取消未完成条带、**删除条带（点选）**、
  重设参考线；完成后返回编辑。
- **条带标注**：
  - **泳道名称**：下拉框显示 `序号 (当前名称)`，选中后输入新名称并 `应用名称`；
    `恢复自动` 回到 `1、2… / M`。名称颜色可选黑 / 白 / 红。
  - **指示剂前沿**：显示当前位置和到加样线的距离；`点击标注`、`删除`，
    或输入 mm 后 `设置`。
  - **条带列表**：所有条带一行一条（泳道、带号、距离、分子量、名称），
    点行选中并在画布高亮。
  - **分子量显示**：`Marker 标尺`、`所有条带分子量` 两个开关；
    标尺位置可选 **自动 / 泳道旁 / 图左 / 图右**。自动模式下，
    左半边 Marker 的标尺画在泳道左侧，避免盖住右侧样品泳道。
  - **名称表单**：名称、是否显示分子量、左侧/右侧/自动、颜色
    **黑 / 白 / 红** 预设或 `自定…` 系统调色板（文字和箭头同色），
    `应用名称` / `删除名称`；`图上点选` 可直接在画布上点条带，
    选中后自动填入表单。
- **Marker / 定量**：
  - **单位**：可选 **kDa**（蛋白）或 **bp**（核酸）；切换后标尺、条带名称、
    表格列和 CSV 都使用该单位。
  - **Marker 分子量**：选择泳道 → `设为/取消 Marker` → 按从上到下填写
    该泳道各条带的数值（逗号分隔）→ `应用分子量`；按 `Enter` 或离开输入框
    也会立即应用。`清除` 可清空。
  - 自动做 Marker 距离–log10(分子量) 线性拟合，显示方程和 R²。
  - `打开标准曲线与定量表` 弹出窗口：左边是拟合图，右边是方程/R²，
    下方表格给出每条带的**拟合/插值分子量、平均灰度、最小/最大、背景、
    净信号、面积**。
  - `导出定量 CSV` 可单独保存这张表。
- **输出**：保存 PNG / CSV、适应窗口、关闭窗口。

所有操作都有按钮，键盘快捷键仍然保留。

## 安装

```bash
git clone https://github.com/HoshimiyaMukuro499/SUEPA.git
cd SUEPA
pip install -r requirements.txt
python suepa.py
```

环境要求：

- Python 3.9+
- `numpy`、`opencv-python`、`matplotlib`
- `tkinter`（Windows / macOS 官方 Python 自带；Linux 需安装 `python3-tk`）

也可以直接使用 Windows 单文件 exe：见 [Windows 可执行文件](#windows-可执行文件)。

## 快速开始

1. 运行 `python suepa.py`，选择图片；需要时先在 **图片处理** 页裁剪或翻转。
2. **① 加样参考线**：点击凝胶上侧加样位置；直接按 `Enter` 用图像上边缘。
3. **② 划分泳道**：从左到右点击每条泳道中心，按 `Enter` 进入测量。
4. **③ 测量条带**：点击条带上边缘、再点下边缘；Marker 泳道按 `m` 标记后可
   连续测多条带。
5. **Marker / 定量**：选择单位（kDa 或 bp），选择 Marker 泳道，输入各条带数值并 `应用分子量`。
6. **条带标注**：点击标注指示剂前沿；在条带列表选中条带，填名称、选颜色和
   侧别，点 `应用名称`。
7. **显示图层**：勾选要输出的内容；可先点 `论文图` 预设。
8. `保存 PNG / CSV` 或按 `q` 保存；保存后仍可切回编辑或调整图层再保存。
   再按 `q` / `Enter` 或点 `关闭窗口` 退出。

## 继续编辑已有结果

`保存 PNG / CSV` 会生成两个需要配套保存的文件：

- `<前缀>_lane_measurements.csv`：泳道、条带、Marker 分子量、名称、颜色、单位等
- `<前缀>_gel_flipped.png` 或 `<前缀>_gel.png`：对应的凝胶图

两者放在**同一文件夹**。继续编辑有两种方式：

1. **界面**：打开 SUEPA → **图片处理** → **打开已有标注继续编辑（CSV）** →
   选择 `*_lane_measurements.csv`。程序会自动找同目录的凝胶图，恢复所有标注。
2. **命令行**：

   ```bash
   python suePA.py --from-csv 4-8_Merge_lane_measurements.csv --edit
   ```

载入后停在测量条带步骤，可直接改泳道名、条带、Marker 分子量、名称/颜色和
指示剂前沿；改完点 `保存 PNG / CSV` 或按 `q`。

![继续编辑已有结果](docs/reopen.png)

> 如果关闭程序前没有保存，就没有 CSV 可以恢复；CSV 和对应凝胶图不要分开移动。

## Marker、标准曲线与灰度

![Marker 单位与标准曲线](docs/marker_tab.png)

1. 先在 ③ 测量条带步骤里，把 Marker 泳道的每一条带都测出来。
2. 打开 **Marker / 定量**，选择单位（kDa 或 bp）和 Marker 泳道，按从上到下的顺序输入数值。
   输入数量必须等于该泳道条带数。
3. 标准曲线使用所有 Marker 点做 `log10(分子量) – 距离` 线性拟合：
   - `拟合分子量`：由全局拟合线计算；
   - `插值分子量`：由相邻 Marker 分段对数线性插值；
   - 超出 Marker 距离范围的拟合值带 `~`。
4. 灰度统计以“泳道内、所有条带之外”的像素中位数作为背景：
   - 条带均值低于背景 → 暗带，净信号 = 背景 − 均值；
   - 条带均值高于背景 → 亮带，净信号 = 均值 − 背景。
5. `导出定量 CSV` 保存拟合/插值分子量和全部灰度列。

## 常用按键

| 按键 | 作用 |
| --- | --- |
| 左键 | 设定参考线 / 添加泳道中心 / 点条带上下边缘 / 命名模式点条带 |
| `Enter` / `n` | 完成当前泳道，进入下一条（最后一条不会自动保存） |
| `m` | 当前泳道设为 / 取消 Marker |
| `k` | 输入当前 Marker 各条带的分子量（kDa 或 bp） |
| `l` | 进入 / 退出条带命名模式 |
| `Delete` | 命名模式下删除所选条带的名称 |
| `s` | 跳过当前泳道（无可见条带） |
| `t` | 标注指示剂前沿 |
| `b` / `z` / `d` | 上一条泳道 / 撤销最后一条带 / 清空当前泳道 |
| `c` | 框选裁剪 |
| `f` | 重新设定加样参考线（已有距离自动重算） |
| `q` | 第一次保存并停留；再按一次关闭 |
| `r` / 滚轮 / 方向键 | 适应窗口 / 缩放 / 平移 |
| `h` / `?` | 显示 / 隐藏按键说明 |

## 命令行

```bash
python suepa.py                  # 弹窗选择图片
python suepa.py --src image.tif  # 直接指定图片
python suepa.py --rectify        # 自动提取凝胶区域
python suepa.py --rectify --flip # 提取后水平翻转
python suepa.py --manual-corners # 手动点凝胶四角
python suepa.py --demo           # 无交互生成示例标注图
```

| 参数 | 说明 |
| --- | --- |
| `--src` | 图片路径；省略时弹出文件选择框 |
| `--out-prefix` | 输出文件名前缀（默认为图片文件名） |
| `--rectify` | 自动检测凝胶四角并透视校正 |
| `--manual-corners` | 手动点击凝胶四角（隐含 `--rectify`） |
| `--flip` | 水平翻转图像 |
| `--demo` | 无交互，用预设示例生成标注图 |
| `--mm-per-px` | 覆盖比例（mm/像素） |
| `--marker-kda` | Marker 分子量，按从上到下逗号分隔 |
| `--mw-unit` | 分子量单位：`kDa`（蛋白，默认）或 `bp`（核酸） |
| `--from-csv` | 从已有 `*_lane_measurements.csv` 还原并重绘 |
| `--edit` | 配合 `--from-csv`：打开交互窗口继续编辑 |
| `--dye-front-mm` / `--dye-front-px` | 给已有结果补标指示剂前沿 |
| `--crop-rect x0,y0,x1,y1` | 手动指定旧结果的裁剪区域 |
| `--paper-style` | 输出论文展示样式（隐藏测量层，保留名称与 Marker 标尺） |

## 输出与 CSV

| 文件 | 内容 |
| --- | --- |
| `<前缀>_gel.png` / `<前缀>_gel_flipped.png` | 实际用于标注的凝胶图，供 `--from-csv` 还原 |
| `<前缀>_lane_annotated.png` | 最终标注图 |
| `<前缀>_lane_measurements.csv` | 主测量长表，一条带一行 |
| `<前缀>_quantification.csv` | 定量表：拟合/插值 kDa + 灰度统计 |

主 CSV 主要列：

`lane_index, label, lane_name, is_marker, band_index, band_count,
x_center_px, x_left_px, x_right_px, y_top_px, y_bottom_px, y_center_px,
thickness_px, thickness_value, distance_px, distance_value, marker_kda,
estimated_kda, mw_extrapolated, band_name, label_side, label_show_mw,
label_color, dye_front_px, dye_front_value, img_x0_px, img_y0_px,
img_w_px, img_h_px, unit, mw_unit, note`

- `label`：渲染用泳道名（手动名优先，否则自动编号）。
- `lane_name`：手动泳道名；空表示使用自动编号，`--from-csv` 会恢复。
- `marker_kda`：Marker 泳道手工输入的分子量；单位见 `mw_unit`。
- `estimated_kda`：分段插值得到的表观分子量；`mw_extrapolated=1` 表示外推。
- `unit`：距离单位（mm / px）；`mw_unit`：分子量单位（kDa / bp）。
- `band_name` / `label_side` / `label_show_mw` / `label_color`：条带名称标注，
  包括文字与箭头颜色，`--from-csv` 会恢复。
- `img_*`：应用内裁剪区域，用于下次精确还原。

## Windows 可执行文件

仓库提供单文件 `dist/SUEPA.exe`（约 229 MB），图标为 `suepa.ico` / `suepa.png`。

- 双击 `SUEPA.exe` 打开界面；也可以命令行传图片：
  `SUEPA.exe --src 图片.tif`
- 打包版的 PNG / CSV 默认写到 **exe 所在文件夹**；建议把 exe 放到自己的工作目录
  再运行。
- 首次启动需要解包，约几秒钟；文件较大，因为打包了 Python、numpy、OpenCV、
  matplotlib 和 MKL 运行库。
- exe 未签名，Windows 可能弹 SmartScreen，点“更多信息 → 仍要运行”。

重新打包：

```bash
pip install pyinstaller
build_exe.bat
```

`build_exe.bat` 会调用 PyInstaller，生成 `dist\SUEPA.exe`。

## 项目结构

```
suepa.py                主程序（Tk UI + Matplotlib 画布）
suepa.ico / suepa.png   应用图标
build_exe.bat           PyInstaller 打包脚本
requirements.txt        运行依赖
docs/screenshot.png     README 界面截图
README.md
LICENSE                 MIT
```

## 注意事项

- `--from-csv` 会重写同名 CSV / PNG；运行前请关闭 Excel / 看图软件，
  文件被占用时会自动写到 `_alt` 文件。
- 支持中文路径（内部使用 `imdecode` / `imencode`）。
- `--rectify` 的比例尺按仪器“拍摄面积 12×15 cm”估算，可用 `--mm-per-px` 覆盖。
- 条带名称默认在图片内部；如果希望像论文那样放在图像外侧，取消
  “显示图层 → 名称在图片内” 即可。
- 灰度统计按“泳道宽度 × 条带上下边缘”的矩形计算；背景取泳道内所有条带之外
  像素的中位数。

## 更新记录

### 0.4.4 — 2026-12-06

- 条带名称和所有条带分子量文字现在共用同一个“条带/分子量”字号；
  不再让分子量文字比条带名称小一号。

### 0.4.3 — 2026-12-06

- 修正 Marker 分子量输入后的即时显示：按 `Enter`、点“应用分子量”或
  离开输入框都会立即应用并重绘；不再需要切换标签或重新输入。
- 新增 **泳道字号 / 条带字号** 手动调整（显示图层页，5–24 pt）。
- README 与界面说明同步更新。

### 0.4.2 — 2026-12-06

- 修正 Marker 分子量标尺位置：左半边 Marker 现在画在泳道左侧（图像外/边距），
  不再把 5000/3000/… 盖到右侧样品泳道上。
- 在 **条带标注** 页新增 **分子量显示** 控制：Marker 标尺开关、
  所有条带分子量开关、标尺位置（自动 / 泳道旁 / 图左 / 图右）。
- Marker 标尺与显示图层的同名开关保持同步。

### 0.4.1 — 2026-12-06

- 修复“填完 Marker 分子量后图里看不到”的问题：
  - **中间 Marker 泳道**也会在泳道旁绘制分子量标尺，不再只限图像左右边缘。
  - 新增 **显示图层 → 所有条带分子量**（默认勾选）：填入 Marker 后，
    每个非 Marker 条带旁自动显示 `≈ 49 kDa` / `≈ 500 bp`。
- Marker 标尺单位跟随 kDa / bp 设置。

### 0.4.0 — 2026-12-06

- Marker 分子量单位可选 **kDa**（蛋白）或 **bp**（核酸）；标尺、条带名称、
  标准曲线、定量表和 CSV 都跟随该单位。
- 新增 **图片处理 → 打开已有标注继续编辑（CSV）**，可在界面里恢复
  `*_lane_measurements.csv` + 对应凝胶图后继续编辑。
- CSV 新增 `mw_unit` 列；`--mw-unit` 可在命令行指定单位。
- README 增加“继续编辑已有结果”说明。

### 0.3.0 — 2026-12-06

- 新增**泳道手动命名**：侧边栏选择泳道序号，输入任意名称并应用；
  可恢复自动编号。
- 新增**标注字体颜色**：条带名称和泳道名称都支持黑 / 白 / 红预设，
  条带名称另可自定义颜色；白字自动配深色底框。
- CSV 新增 `lane_name` 列，`--from-csv` 会恢复手动泳道名和颜色。
- README 增加界面截图、安装/使用/CSV 说明。

### 0.2.0

- 原生 Tk/ttk 六标签界面；裁剪/翻转、编辑撤销、条带列表、Marker 分子量、
  标准曲线、灰度统计；条带名称颜色与图片内外位置。

### 0.1.0

- 初始版本：泳道/条带测量、距离与厚度、Marker 标尺、指示剂前沿、
  CSV/PNG 导出。

## License

[MIT](LICENSE)
