# GazeKit command-line quick start · 命令行快速开始

Extract the ZIP on its target platform. Open a terminal in the extracted folder.
The executable contains Python and the Excel writer. Each run needs a new output directory.

把 ZIP 完整解压到对应系统，在该目录打开终端。程序自带 Python 与 Excel 导出依赖。每次运行使用新的输出目录。

## Windows x64 · PowerShell

```powershell
.\gazekit.exe demo --out demo-output --excel
.\gazekit.exe analyze --input synthetic.json --config custom.json --out custom-output --excel
```

## macOS · Apple silicon

```sh
./gazekit demo --out demo-output --excel
./gazekit analyze --input synthetic.json --config custom.json --out custom-output --excel
```

These builds have no publisher code signature or Apple notarization. The operating system may ask for confirmation. A Python installation from the repository is also available.

二进制包没有发布者签名或 Apple 公证，系统可能提示确认。也可以从仓库安装 Python 源码版。

## Check the demo · 核对示例

The default demo should yield 15 samples, 12 valid samples and 6 fixations. Face duration is 180 ms. The three eye boxes receive 60, 120 and 120 ms. Overlapping hits count toward each region. Never add the three values to estimate face time.

默认合成示例有 15 个采样点、12 个有效点和 6 次注视。全脸共 180 毫秒，小中大眼框分别为 60、120、120 毫秒。重叠区域会同时命中，不能相加作为全脸时长。

- `result.json` contains settings, diagnostics, quality, decisions and summary tables.
- `config.json` can be passed to `--config` for another run with the same settings.
- `samples.jsonl` stores one alignment and hit record per raw sample.
- `fixations.csv`, `summary.csv` and `eye_sizes.csv` are included for nonempty tables.
- `--excel` adds `analysis.xlsx` with IDs and nanosecond timestamps stored as text.
- `build.json` identifies the version, source commit, build system and architecture.

## Neon exports · Neon 数据

Use the original unpacked CSV folders for one recording. Use the actual scene size in the configuration, especially when more than one face is visible. This command uses the custom regions and threshold in the supplied example. Omit the config for the default eye-size comparison.

指定单条录制的原始 CSV 目录，按真实画面宽高填写配置。以下命令使用自定义区域与阈值，省略配置参数即可使用默认三档眼框。在 Windows 中将程序名改成 `.\gazekit.exe`。

```sh
./gazekit neon --raw "path/to/raw" --mapper "path/to/mapper" --config custom.json --out new-results --excel
```

Keep all inputs, identifiers and results local. For a recording in a different format, see the [repository](https://github.com/lllleolin-max/GazeKit) for the normalized JSON contract, method notes and individual component examples.
