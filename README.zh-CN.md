# GazeKit · 眼动实验组件库

[English](README.md) · [Agent 组装指南](AGENTS.md) · [机器可读目录](catalog.json) · [下载与版本](https://github.com/lllleolin-max/GazeKit/releases)

GazeKit 把眼动实验中的时间对齐、动态兴趣区（AOI）、多区域命中、注视归属与导出拆成 11 个可单独使用的 Python 模块。你可以让 Agent 只取实验用得上的部分，也可以运行整条人脸注意分析流程。

核心计算使用 Python 3.10 及以上版本的标准库。全部计算在本地进行，示例数据为程序合成。

## 直接交给 Agent

可以把下面这段话与实验需求一起发给代码 Agent。

> 请读取 https://github.com/lllleolin-max/GazeKit 的 AGENTS.md 和 catalog.json，先说明本实验需要哪些组件、各组件的输入输出和缺失的实验专用逻辑。用 tools/pick.py 导出最小依赖集合，在新的环境中运行随附示例和测试，再接入我的数据。保留时间戳单位、无效采样、重叠区域和统计分母的定义。告诉我用了哪个版本、哪些参数，提供一组可以复算的合成结果。不要上传任何真实被试资料。

## 跑通示例

在新的 Python 环境中执行以下命令。只想试用软件的用户也可下载对应系统的命令行包，按照[中文启动说明](docs/CLI.md)操作。

```sh
git clone https://github.com/lllleolin-max/GazeKit.git
cd GazeKit
python -m pip install ".[excel]"
python -m gazekit demo --out runs/demo --excel
```

打开 `runs/demo/analysis.xlsx`。合成样例包含 15 个采样点、12 个有效点、6 次注视。全脸共 180 毫秒，小、中、大眼框分别为 60、120、120 毫秒。一次注视可以命中多个眼框，计算全脸时长时只计一次。

查看 `result.json` 可核对实际参数和统计结果，`samples.jsonl` 每行对应一个原始采样点。重复运行时请指定新目录。要复用同一版本的全部参数，可传入 `--config runs/demo/config.json`。

## 按需提取

只提取人脸动态 AOI、时间对齐和注视投票时，先预览依赖，再导出到新的目录。

```sh
python tools/pick.py --list
python tools/pick.py aoi-membership time-alignment fixation-voting
python tools/pick.py aoi-membership time-alignment fixation-voting --out ../my-gaze-kit
```

工具会补齐 `face-geometry` 与 `dynamic-aoi`，一共 5 个模块。每个组件都附带源码、用法、方法说明、示例、测试与许可证。导出包和完整版都使用 `gazekit` 作为导入名，请在另一个独立环境中测试导出包。

```sh
cd ../my-gaze-kit
python -m pip install .
python recipes/face_attention.py
python -m unittest discover -s tests -v
```

| 实验问题 | 建议入口 |
|---|---|
| 屏幕上的词语切换时，视线对应哪个画面？ | [时间对齐](components/time-alignment/) · [阅读示例](recipes/screen_alignment.py) |
| 头部旋转、远近变化后怎样重建区域？ | [人脸坐标](components/face-geometry/) · [动态区域](components/dynamic-aoi/) |
| 多人画面中如何短时选择一个目标？ | [几何跟踪](components/face-tracking/) |
| 左右眼框、双眼框能否同时命中？ | [独立命中](components/aoi-membership/) |
| 改变注视阈值或眼框大小会怎样？ | [注视归属](components/fixation-voting/) · [区域敏感性](components/aoi-sensitivity/) · [阈值示例](recipes/threshold_sweep.py) |
| 如何读取 Neon 导出并安排被试目录？ | [文件读取](components/neon-reader/) · [被试配对计划](components/participant-organizer/) |
| 如何生成质检图、视频或 Excel？ | [叠加预览](components/gaze-overlay/) · [表格导出](components/excel-export/) |

## 连接实验数据

回到完整仓库。先用合成数据生成一对 Neon 风格的输入目录，再把路径换成你保存在本地的单条录制。其他设备可按[输入规范](docs/METHODS.md)编写适配器。

```sh
python examples/make_neon.py runs/neon-input
python -m gazekit neon --raw runs/neon-input/raw --mapper runs/neon-input/mapper --out runs/neon --excel
python -m gazekit analyze --input examples/synthetic.json --config examples/custom.json --out runs/custom
```

默认对齐上限 50 毫秒，检测与场景帧对齐上限 10 毫秒。每次注视的区域占比以有效采样数为分母，达到 50% 即可命中。脸内与脸外平票时归脸内。无有效采样与没有采样分别记录。时长按整次注视的起止时间差计算。

分析前确认画面尺寸、时间基准、有效点条件与研究方法。多人跟踪依据几何位置和移动连续性，可能切换目标，需要人工复核。程序使用已有关键点和注视事件。真实数据、视频、个人档案与分析结果请保留在本地。

接入其他设备时，可让 Agent 按[录制数据规范](schemas/recording.schema.json)与[配置规范](schemas/config.schema.json)生成 JSON。在源码仓库执行 `python -m pip install ".[dev]"` 后，使用 `python tools/validate_inputs.py examples/synthetic.json --config examples/custom.json` 校验格式并试算，无需写出结果文件。

详见[统计口径](docs/METHODS.md)、[验证记录](docs/VALIDATION.md)、[贡献指南](CONTRIBUTING.md)和 [MIT 许可](LICENSE)。
